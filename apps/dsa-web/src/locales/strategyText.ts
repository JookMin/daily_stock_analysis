import type { UiLanguage } from '../i18n/uiText';

type StrategyText = { name: string; description: string };

export type LocalizableSkill = { id: string; name: string; description: string };

type MessageSkillSource = {
  skills?: string[];
  skill?: string;
  skillNames?: string[];
  skillName?: string;
};

/**
 * Display text for the bundled strategies in `strategies/*.yaml`.
 *
 * The skills API returns the YAML `display_name` / `description`, which are
 * Chinese only. `zh` mirrors the bundled YAML so a skill is only translated
 * while the API still returns the bundled text; a user override or custom
 * skill with the same id keeps whatever text the API returns.
 */
export const BUILTIN_STRATEGY_TEXT: Record<string, Record<UiLanguage, StrategyText>> = {
  bottom_volume: {
    zh: { name: '底部放量', description: '检测长期下跌后底部放量信号，潜在趋势反转信号。' },
    en: { name: 'Bottom Volume Surge', description: 'Detects a volume surge at the bottom after a prolonged decline, a potential trend-reversal signal.' },
    ko: { name: '바닥 거래량 급증', description: '장기 하락 후 바닥권 거래량 급증을 감지하는 잠재적 추세 반전 신호입니다.' },
  },
  box_oscillation: {
    zh: { name: '箱体震荡', description: '识别价格箱体区间，在箱底买入、箱顶减仓，适用于横盘震荡行情。' },
    en: { name: 'Box Range Trading', description: 'Identifies the price box range: buy near the bottom and trim near the top. Suited to sideways markets.' },
    ko: { name: '박스권 매매', description: '가격 박스권을 식별해 박스 하단에서 매수하고 상단에서 비중을 줄입니다. 횡보장에 적합합니다.' },
  },
  bull_trend: {
    zh: { name: '默认多头趋势', description: '默认个股分析优先策略，识别多头排列、趋势延续与回踩低吸机会。' },
    en: { name: 'Default Bull Trend', description: 'Default stock analysis strategy: identifies bullish moving-average alignment, trend continuation and pullback entry opportunities.' },
    ko: { name: '기본 상승 추세', description: '기본 종목 분석 우선 전략으로, 정배열, 추세 지속 및 눌림목 저점 매수 기회를 식별합니다.' },
  },
  chan_theory: {
    zh: { name: '缠论', description: '基于缠论笔、线段、中枢结构，判断趋势级别、买卖点与背驰信号。' },
    en: { name: 'Chan Theory', description: 'Uses Chan Theory strokes, segments and pivots to judge trend level, buy/sell points and divergence signals.' },
    ko: { name: '찬 이론', description: '찬 이론의 필(笔), 선분, 중추 구조를 기반으로 추세 레벨, 매수·매도 포인트와 다이버전스 신호를 판단합니다.' },
  },
  dragon_head: {
    zh: { name: '龙头策略', description: '板块轮动中识别龙头股。适用于板块启动或行业催化剂出现时。' },
    en: { name: 'Dragon Head', description: 'Identifies sector-leading stocks during sector rotation. Suited to sector breakouts or new industry catalysts.' },
    ko: { name: '주도주 전략', description: '섹터 순환 속에서 주도주를 식별합니다. 섹터가 시동을 걸거나 업종 촉매가 나타날 때 적합합니다.' },
  },
  emotion_cycle: {
    zh: { name: '情绪周期', description: '基于市场情绪、换手率与量价结构，识别情绪低点（恐慌底）与情绪高点（狂热顶），逆情绪布局。' },
    en: { name: 'Sentiment Cycle', description: 'Uses market sentiment, turnover and price-volume structure to spot sentiment lows (panic bottoms) and highs (euphoric tops) for contrarian positioning.' },
    ko: { name: '심리 사이클', description: '시장 심리, 회전율, 가격·거래량 구조를 바탕으로 심리 저점(공포 바닥)과 고점(과열 천장)을 식별해 역발상으로 포지션을 구축합니다.' },
  },
  event_driven: {
    zh: { name: '事件驱动', description: '围绕业绩、政策、并购、订单、产品发布等事件，评估催化强度、兑现概率和风险边界。' },
    en: { name: 'Event Driven', description: 'Assesses catalyst strength, likelihood of realization and risk boundaries around earnings, policy, M&A, orders and product launches.' },
    ko: { name: '이벤트 드리븐', description: '실적, 정책, M&A, 수주, 신제품 발표 등의 이벤트를 중심으로 촉매 강도, 실현 가능성과 리스크 범위를 평가합니다.' },
  },
  expectation_repricing: {
    zh: { name: '预期重估', description: '分析业绩预期、政策预期和估值预期的变化，寻找预期差修复或预期过热后的回落风险。' },
    en: { name: 'Expectation Repricing', description: 'Analyzes shifts in earnings, policy and valuation expectations to find expectation-gap recovery or pullback risk after overheated expectations.' },
    ko: { name: '기대 재평가', description: '실적·정책·밸류에이션 기대의 변화를 분석해 기대 격차 회복 기회 또는 기대 과열 후 하락 리스크를 찾습니다.' },
  },
  growth_quality: {
    zh: { name: '成长质量', description: '结合收入利润增长、ROE、现金流和行业空间，识别高质量成长股与成长失速风险。' },
    en: { name: 'Growth Quality', description: 'Combines revenue and profit growth, ROE, cash flow and industry headroom to identify high-quality growth stocks and growth-stall risk.' },
    ko: { name: '성장 퀄리티', description: '매출·이익 성장, ROE, 현금흐름과 업종 성장 여력을 종합해 고품질 성장주와 성장 둔화 리스크를 식별합니다.' },
  },
  hot_theme: {
    zh: { name: '热点题材', description: '跟踪政策、产业和市场热点，判断题材强度、板块扩散和个股相对强弱。' },
    en: { name: 'Hot Theme', description: 'Tracks policy, industry and market hot spots to judge theme strength, sector spillover and the relative strength of individual stocks.' },
    ko: { name: '핫이슈 테마', description: '정책, 산업 및 시장 핫이슈를 추적해 테마 강도, 섹터 확산과 개별 종목의 상대 강도를 판단합니다.' },
  },
  ma_golden_cross: {
    zh: { name: '均线金叉', description: '检测均线金叉配合量能确认信号，经典的趋势反转/延续信号。' },
    en: { name: 'MA Golden Cross', description: 'Detects moving-average golden crosses confirmed by volume, a classic trend reversal/continuation signal.' },
    ko: { name: '이동평균선 골든크로스', description: '거래량으로 확인된 이동평균선 골든크로스를 감지하는 대표적인 추세 반전/지속 신호입니다.' },
  },
  one_yang_three_yin: {
    zh: { name: '一阳夹三阴', description: '检测一阳夹三阴K线整理形态，趋势延续入场信号。' },
    en: { name: 'One Yang Three Yin', description: 'Detects the one-yang-three-yin candlestick consolidation pattern, a trend-continuation entry signal.' },
    ko: { name: '일양협삼음', description: '양봉 사이에 음봉 3개가 끼인 캔들 조정 패턴을 감지하는 추세 지속 진입 신호입니다.' },
  },
  shrink_pullback: {
    zh: { name: '缩量回踩', description: '检测缩量回踩均线支撑信号，趋势延续的理想入场点。' },
    en: { name: 'Shrink Volume Pullback', description: 'Detects low-volume pullbacks to moving-average support, an ideal trend-continuation entry point.' },
    ko: { name: '거래량 감소 눌림목', description: '거래량이 줄어든 상태에서 이동평균선 지지까지 눌리는 신호를 감지하며, 추세 지속의 이상적인 진입 시점입니다.' },
  },
  volume_breakout: {
    zh: { name: '放量突破', description: '检测放量突破阻力位信号。适用于股价接近已知阻力位时。' },
    en: { name: 'Volume Breakout', description: 'Detects breakouts above resistance on rising volume. Suited to prices approaching a known resistance level.' },
    ko: { name: '거래량 동반 돌파', description: '거래량 증가와 함께 저항선을 돌파하는 신호를 감지합니다. 주가가 알려진 저항선에 근접할 때 적합합니다.' },
  },
  wave_theory: {
    zh: { name: '波浪理论', description: '基于艾略特波浪理论的推动浪与调整浪结构，判断当前所处浪型与潜在目标价。' },
    en: { name: 'Elliott Wave Theory', description: 'Uses Elliott Wave impulse and corrective structures to judge the current wave and potential price targets.' },
    ko: { name: '엘리엇 파동 이론', description: '엘리엇 파동 이론의 충격파와 조정파 구조를 바탕으로 현재 파동 위치와 잠재 목표가를 판단합니다.' },
  },
  bollinger_squeeze: {
    zh: { name: '布林带收口突破', description: '识别布林带带宽极值收口后的放量方向突破，结合ATR波动扩张与ADX确认趋势启动。' },
    en: { name: 'Bollinger Squeeze', description: 'Detects directional volume breakouts after extreme Bollinger bandwidth compression using ATR expansion and ADX confirmation.' },
    ko: { name: '볼린저 밴드 수축 돌파', description: '볼린저 밴드 폭이 극단적으로 수축한 뒤 거래량을 동반한 방향성 돌파를 식별하고, ATR 변동성 확대와 ADX로 추세 시작을 확인합니다.' },
  },
  rsi_mean_reversion: {
    zh: { name: 'RSI/KDJ 均值回归', description: '在震荡市利用ADX过滤强趋势，结合RSI超卖、KDJ低位金叉与布林带下轨偏离捕捉均值回归机会。' },
    en: { name: 'RSI/KDJ Mean Reversion', description: 'Filters strong trends with ADX in sideways markets and captures rebound setups via RSI oversold, low KDJ crosses, and lower-band deviations.' },
    ko: { name: 'RSI/KDJ 평균 회귀', description: '횡보장에서 ADX로 강한 추세를 걸러내고, RSI 과매도, KDJ 저점 골든크로스, 볼린저 밴드 하단 이탈을 결합해 평균 회귀 기회를 포착합니다.' },
  },
  turtle_donchian: {
    zh: { name: '海龟唐奇安趋势', description: '经典海龟交易法则，以20日唐奇安高点突破入场、10日低点或2倍ATR动态止损并按波动率控制仓位。' },
    en: { name: 'Turtle Donchian', description: 'Classic Turtle rule system entering on 20-day Donchian breakouts with 10-day low or 2x ATR stops and volatility-sized risk.' },
    ko: { name: '터틀 돈치안 추세', description: '고전적인 터틀 트레이딩 규칙으로, 20일 돈치안 고점 돌파 시 진입하고 10일 저점 또는 2배 ATR 동적 손절을 적용하며 변동성에 따라 포지션 규모를 조절합니다.' },
  },
  momentum_quality: {
    zh: { name: '动量低波复合因子', description: '融合20/60日价格动量、年化波动率与最大回撤约束，辅以VWAP/OBV资金流确认的中期量化多因子策略。' },
    en: { name: 'Momentum Low-Vol Quality', description: 'Blends 20/60-day momentum with annualized volatility and max-drawdown limits, confirmed by VWAP and OBV money flow.' },
    ko: { name: '모멘텀·저변동성 복합 팩터', description: '20/60일 가격 모멘텀, 연환산 변동성과 최대 낙폭 제약을 결합하고 VWAP/OBV 자금 흐름으로 확인하는 중기 퀀트 멀티팩터 전략입니다.' },
  },
  vcp_breakout: {
    zh: { name: 'VCP 波动收敛突破', description: '基于Minervini波动收敛形态，筛选多头排列中振幅与成交量逐级收敛、紧贴阶段高点蓄势突破的强势股。' },
    en: { name: 'VCP Breakout', description: 'Based on Minervini Volatility Contraction Pattern, screens Stage-2 leaders with tightening range and dry volume near highs.' },
    ko: { name: 'VCP 변동성 수축 돌파', description: 'Minervini 변동성 수축 패턴(VCP)을 기반으로, 정배열 속에서 진폭과 거래량이 단계적으로 수축하며 구간 고점 부근에서 돌파를 준비하는 강세주를 선별합니다.' },
  },
};

export type StrategyCategoryId = 'all' | 'quant' | 'trend' | 'pattern_reversal' | 'framework';

export const BUILTIN_STRATEGY_CATEGORIES: readonly StrategyCategoryId[] = [
  'all',
  'quant',
  'trend',
  'pattern_reversal',
  'framework',
] as const;

export const STRATEGY_CATEGORY_LABELS: Record<StrategyCategoryId, Record<UiLanguage, string>> = {
  all: { zh: '全部', en: 'All', ko: '전체' },
  quant: { zh: '量化因子', en: 'Quant', ko: '퀀트 팩터' },
  trend: { zh: '趋势顺势', en: 'Trend', ko: '추세 추종' },
  pattern_reversal: { zh: '形态/反转', en: 'Pattern & Reversal', ko: '패턴/반전' },
  framework: { zh: '综合框架', en: 'Framework', ko: '종합 프레임워크' },
};

const STRATEGY_CATEGORY_MAP: Record<string, Exclude<StrategyCategoryId, 'all'>> = {
  bollinger_squeeze: 'quant',
  rsi_mean_reversion: 'quant',
  turtle_donchian: 'quant',
  momentum_quality: 'quant',
  vcp_breakout: 'quant',
  bull_trend: 'trend',
  dragon_head: 'trend',
  ma_golden_cross: 'trend',
  shrink_pullback: 'trend',
  volume_breakout: 'trend',
  bottom_volume: 'pattern_reversal',
  one_yang_three_yin: 'pattern_reversal',
  box_oscillation: 'framework',
  chan_theory: 'framework',
  emotion_cycle: 'framework',
  event_driven: 'framework',
  expectation_repricing: 'framework',
  growth_quality: 'framework',
  hot_theme: 'framework',
  wave_theory: 'framework',
};

const API_CATEGORY_TO_PICKER: Record<string, Exclude<StrategyCategoryId, 'all'>> = {
  quant: 'quant',
  trend: 'trend',
  pattern: 'pattern_reversal',
  reversal: 'pattern_reversal',
  pattern_reversal: 'pattern_reversal',
  framework: 'framework',
  general: 'framework',
};

/** Resolve UI display category bucket for a built-in or custom strategy id. */
export function getStrategyCategory(
  id: string,
  apiCategory?: string | null,
): Exclude<StrategyCategoryId, 'all'> {
  if (typeof apiCategory === 'string') {
    const normalized = apiCategory.trim().toLowerCase();
    if (Object.hasOwn(API_CATEGORY_TO_PICKER, normalized)) {
      return API_CATEGORY_TO_PICKER[normalized];
    }
  }
  if (Object.hasOwn(STRATEGY_CATEGORY_MAP, id)) {
    return STRATEGY_CATEGORY_MAP[id];
  }
  return 'framework';
}

/** Returns the skill with built-in display text translated for the active UI language. */
export function localizeSkill<T extends LocalizableSkill>(skill: T, language: UiLanguage): T {
  // Skill ids come from the API (custom YAML names included), so only look up
  // own keys: ids such as `constructor` must not resolve to Object.prototype.
  if (language === 'zh' || !Object.hasOwn(BUILTIN_STRATEGY_TEXT, skill.id)) {
    return skill;
  }
  const text = BUILTIN_STRATEGY_TEXT[skill.id];
  const localized = text[language];
  return {
    ...skill,
    name: skill.name === text.zh.name ? localized.name : skill.name,
    description: skill.description === text.zh.description ? localized.description : skill.description,
  };
}

const STRATEGY_TEXT_LOCALES: readonly UiLanguage[] = ['zh', 'en', 'ko'];

const GENERAL_LABELS: Record<UiLanguage, string> = { zh: '通用', en: 'General', ko: '일반' };

/** Translates the generic "General" skill label from another UI language; null when `name` is not one. */
function localizeGeneralLabel(name: string, language: UiLanguage): string | null {
  for (const sourceLocale of STRATEGY_TEXT_LOCALES) {
    if (sourceLocale !== language && GENERAL_LABELS[sourceLocale] === name) {
      return GENERAL_LABELS[language];
    }
  }
  return null;
}

/**
 * Localizes a historical/fallback skill display name without treating display
 * names as built-in strategy IDs (prevents custom skills named e.g.
 * `ma_golden_cross` from being mislabeled as the built-in strategy).
 */
export function localizeBuiltInSkillDisplayName(name: string, language: UiLanguage): string {
  const general = localizeGeneralLabel(name, language);
  if (general !== null) {
    return general;
  }
  for (const sourceLocale of STRATEGY_TEXT_LOCALES) {
    if (sourceLocale === language) {
      continue;
    }
    for (const entry of Object.values(BUILTIN_STRATEGY_TEXT)) {
      if (entry[sourceLocale].name === name) {
        return entry[language].name;
      }
    }
  }
  return name;
}

/** Resolves message skill badges/headers using skill IDs when present and display-name lookup otherwise. */
export function resolveMessageSkillLabels(
  msg: MessageSkillSource,
  language: UiLanguage,
  availableSkills?: ReadonlyArray<LocalizableSkill>,
): string[] {
  const skillIds = msg.skills?.length
    ? msg.skills
    : msg.skill
      ? [msg.skill]
      : [];
  const rawNames = msg.skillNames?.length
    ? msg.skillNames
    : msg.skillName
      ? [msg.skillName]
      : [];

  if (skillIds.length > 0) {
    return skillIds.map((id, index) => {
      const rawName = rawNames[index];
      const matched = availableSkills?.find((skill) => skill.id === id);
      if (matched) {
        return localizeSkill(matched, language).name;
      }
      if (Object.hasOwn(BUILTIN_STRATEGY_TEXT, id)) {
        const entry = BUILTIN_STRATEGY_TEXT[id];
        if (!rawName || rawName === id || STRATEGY_TEXT_LOCALES.some((locale) => rawName === entry[locale].name)) {
          return entry[language].name;
        }
        return rawName;
      }
      const fallback = rawName || id;
      return localizeGeneralLabel(fallback, language) ?? fallback;
    });
  }

  return rawNames.map((name) => localizeBuiltInSkillDisplayName(name, language));
}

/** @deprecated Prefer `resolveMessageSkillLabels` / `localizeBuiltInSkillDisplayName`. */
export function localizeSkillLabel(name: string, language: UiLanguage): string {
  return localizeBuiltInSkillDisplayName(name, language);
}
