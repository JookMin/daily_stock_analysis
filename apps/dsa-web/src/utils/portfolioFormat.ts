import { getUiLocale, pickText } from '../i18n/pickText';
import type { UiLanguage } from '../i18n/uiText';
import type {
  PortfolioCashDirection,
  PortfolioCorporateActionType,
  PortfolioFxRefreshResponse,
  PortfolioImportCommitResponse,
  PortfolioImportParseResponse,
  PortfolioPositionItem,
  PortfolioSide,
} from '../types/portfolio';
import { resolveActiveUiLanguage, toDateInputValue } from './format';

export type FxRefreshFeedback = {
  tone: 'neutral' | 'success' | 'warning';
  text: string;
};

export type PortfolioAlertVariant = 'info' | 'success' | 'warning' | 'danger';

export function getTodayIso(): string {
  return toDateInputValue(new Date());
}

export function formatMoney(
  value: number | undefined | null,
  currency = 'CNY',
  language?: UiLanguage,
): string {
  if (value == null || Number.isNaN(value)) return '--';
  const locale = getUiLocale(resolveActiveUiLanguage(language));
  return `${currency} ${Number(value).toLocaleString(locale, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`;
}

export function formatPct(value: number | undefined | null): string {
  if (value == null || Number.isNaN(value)) return '--';
  return `${value.toFixed(2)}%`;
}

export function formatSignedPct(value: number | undefined | null): string {
  if (value == null || Number.isNaN(value)) return '--';
  const sign = value > 0 ? '+' : '';
  return `${sign}${value.toFixed(2)}%`;
}

export function hasPositionPrice(row: PortfolioPositionItem): boolean {
  return row.priceAvailable !== false && row.priceSource !== 'missing';
}

export function formatPositionPrice(row: PortfolioPositionItem): string {
  if (!hasPositionPrice(row)) return '--';
  return row.lastPrice.toFixed(4);
}

export function formatPositionMoney(
  value: number,
  row: PortfolioPositionItem,
  language?: UiLanguage,
): string {
  if (!hasPositionPrice(row)) return '--';
  return formatMoney(value, row.valuationCurrency, language);
}

export function getPositionPriceLabel(row: PortfolioPositionItem, language?: UiLanguage): string {
  const lang = resolveActiveUiLanguage(language);
  if (!hasPositionPrice(row)) return pickText(lang, { zh: '缺价', en: 'No price', ko: '가격 없음' });
  if (row.priceSource === 'realtime_quote') {
    const label = pickText(lang, { zh: '实时价', en: 'Live', ko: '실시간' });
    return row.priceProvider ? `${label} · ${row.priceProvider}` : label;
  }
  if (row.priceSource === 'history_close') {
    const label = pickText(lang, { zh: '收盘价', en: 'Close', ko: '종가' });
    return row.priceStale && row.priceDate ? `${label} · ${row.priceDate}` : label;
  }
  return row.priceSource || pickText(lang, { zh: '未知来源', en: 'Unknown source', ko: '알 수 없는 출처' });
}

export function formatSideLabel(value: PortfolioSide, language?: UiLanguage): string {
  const lang = resolveActiveUiLanguage(language);
  return value === 'buy'
    ? pickText(lang, { zh: '买入', en: 'Buy', ko: '매수' })
    : pickText(lang, { zh: '卖出', en: 'Sell', ko: '매도' });
}

export function formatCashDirectionLabel(value: PortfolioCashDirection, language?: UiLanguage): string {
  const lang = resolveActiveUiLanguage(language);
  return value === 'in'
    ? pickText(lang, { zh: '流入', en: 'Inflow', ko: '유입' })
    : pickText(lang, { zh: '流出', en: 'Outflow', ko: '유출' });
}

export function formatCorporateActionLabel(
  value: PortfolioCorporateActionType,
  language?: UiLanguage,
): string {
  const lang = resolveActiveUiLanguage(language);
  return value === 'cash_dividend'
    ? pickText(lang, { zh: '现金分红', en: 'Cash dividend', ko: '현금 배당' })
    : pickText(lang, { zh: '拆并股调整', en: 'Split / consolidation', ko: '주식 분할 / 병합' });
}

export function formatBrokerLabel(
  value: string,
  displayName?: string,
  language?: UiLanguage,
): string {
  const lang = resolveActiveUiLanguage(language);
  const withName = (name: string) => (lang === 'zh' ? `${value}（${name}）` : `${value} (${name})`);
  if (displayName && displayName.trim()) {
    return withName(displayName.trim());
  }
  if (value === 'huatai') return withName(pickText(lang, { zh: '华泰', en: 'Huatai', ko: '화타이' }));
  if (value === 'citic') return withName(pickText(lang, { zh: '中信', en: 'CITIC', ko: 'CITIC' }));
  if (value === 'cmb') return withName(pickText(lang, { zh: '招商', en: 'CMB', ko: 'CMB' }));
  return value;
}

export function buildFxRefreshFeedback(
  data: PortfolioFxRefreshResponse,
  language?: UiLanguage,
): FxRefreshFeedback {
  const lang = resolveActiveUiLanguage(language);
  if (data.refreshEnabled === false) {
    return {
      tone: 'neutral',
      text: pickText(lang, {
        zh: '汇率在线刷新已被禁用。',
        en: 'Online FX refresh is disabled.',
        ko: '온라인 환율 새로고침이 비활성화되어 있습니다.',
      }),
    };
  }

  if (data.pairCount === 0) {
    return {
      tone: 'neutral',
      text: pickText(lang, {
        zh: '当前范围无可刷新的汇率对。',
        en: 'No FX pairs to refresh in the current scope.',
        ko: '현재 범위에 새로고침할 통화쌍이 없습니다.',
      }),
    };
  }

  if (data.updatedCount > 0 && data.staleCount === 0 && data.errorCount === 0) {
    return {
      tone: 'success',
      text: pickText(lang, {
        zh: `汇率已刷新，共更新 ${data.updatedCount} 对。`,
        en: `FX rates refreshed (${data.updatedCount} ${data.updatedCount === 1 ? 'pair' : 'pairs'} updated).`,
        ko: `환율을 새로고침했습니다(통화쌍 ${data.updatedCount}개 업데이트).`,
      }),
    };
  }

  const summary = pickText(lang, {
    zh: `更新 ${data.updatedCount} 对，仍过期 ${data.staleCount} 对，失败 ${data.errorCount} 对。`,
    en: `Updated ${data.updatedCount}, stale ${data.staleCount}, failed ${data.errorCount}.`,
    ko: `업데이트 ${data.updatedCount}개, 만료 ${data.staleCount}개, 실패 ${data.errorCount}개.`,
  });
  if (data.staleCount > 0) {
    return {
      tone: 'warning',
      text: pickText(lang, {
        zh: `已尝试刷新，但仍有部分货币对使用 stale/fallback 汇率。${summary}`,
        en: `Refresh attempted, but some pairs still use stale/fallback rates. ${summary}`,
        ko: `새로고침을 시도했지만 일부 통화쌍은 여전히 stale/fallback 환율을 사용합니다. ${summary}`,
      }),
    };
  }

  return {
    tone: 'warning',
    text: pickText(lang, {
      zh: `在线刷新未完全成功。${summary}`,
      en: `Online refresh did not fully succeed. ${summary}`,
      ko: `온라인 새로고침이 완전히 성공하지 못했습니다. ${summary}`,
    }),
  };
}

export function getFxRefreshFeedbackVariant(tone: FxRefreshFeedback['tone']): PortfolioAlertVariant {
  if (tone === 'success') return 'success';
  if (tone === 'warning') return 'warning';
  return 'info';
}

export function getCsvParseVariant(result: PortfolioImportParseResponse): PortfolioAlertVariant {
  return result.errorCount > 0 || result.skippedCount > 0 ? 'warning' : 'info';
}

export function getCsvCommitVariant(result: PortfolioImportCommitResponse, isDryRun: boolean): PortfolioAlertVariant {
  if (isDryRun) return 'info';
  return result.failedCount > 0 || result.duplicateCount > 0 ? 'warning' : 'success';
}
