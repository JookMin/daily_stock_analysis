import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import { UiLanguageProvider } from '../../contexts/UiLanguageContext';
import { UiLanguageToggle } from '../../components/i18n/UiLanguageToggle';
import { getSettingsHelpContent } from '../../locales/settingsHelp';
import { formatDate } from '../../utils/format';
import {
  normalizeUiLanguage,
  resolveInitialUiLanguage,
  UI_LANGUAGE_STORAGE_KEY,
} from '../../utils/uiLanguage';
import { getUiLocale, pickText } from '../pickText';
import { UI_TEXT } from '../uiText';

const placeholders = (value: string) => (value.match(/\{\w+\}/g) ?? []).sort();

describe('Korean UI language', () => {
  afterEach(() => {
    window.localStorage.removeItem(UI_LANGUAGE_STORAGE_KEY);
    document.documentElement.lang = '';
  });

  it('normalizes ko and still rejects unsupported values', () => {
    expect(normalizeUiLanguage('ko')).toBe('ko');
    expect(normalizeUiLanguage('zh')).toBe('zh');
    expect(normalizeUiLanguage('en')).toBe('en');
    expect(normalizeUiLanguage('ko-KR')).toBeNull();
    expect(normalizeUiLanguage('fr')).toBeNull();
  });

  it('detects Korean browsers and keeps the zh default for other languages', () => {
    expect(resolveInitialUiLanguage({
      storage: null,
      navigatorLike: { language: 'ko-KR', languages: ['ko-KR', 'en-US'] },
    })).toBe('ko');
    expect(resolveInitialUiLanguage({
      storage: null,
      navigatorLike: { language: 'ko', languages: ['ko'] },
    })).toBe('ko');
    expect(resolveInitialUiLanguage({
      storage: null,
      navigatorLike: { language: 'fr-FR', languages: ['fr-FR', 'ko-KR'] },
    })).toBe('ko');
    expect(resolveInitialUiLanguage({
      storage: null,
      navigatorLike: { language: 'ja-JP', languages: ['ja-JP'] },
    })).toBe('zh');
  });

  it('has a ko dictionary with exactly the zh keys and matching placeholders', () => {
    const zhKeys = Object.keys(UI_TEXT.zh).sort();
    const koKeys = Object.keys(UI_TEXT.ko).sort();
    expect(koKeys).toEqual(zhKeys);

    for (const key of zhKeys as Array<keyof typeof UI_TEXT.zh>) {
      expect(placeholders(UI_TEXT.ko[key]), key).toEqual(placeholders(UI_TEXT.zh[key]));
      expect(UI_TEXT.ko[key].length, key).toBeGreaterThan(0);
    }
  });

  it('picks Korean text, falls back to English, and maps the Intl locale', () => {
    expect(pickText('ko', { zh: '中', en: 'EN', ko: '한' })).toBe('한');
    expect(pickText('ko', { zh: '中', en: 'EN' })).toBe('EN');
    expect(pickText('zh', { zh: '中', en: 'EN', ko: '한' })).toBe('中');
    expect(pickText('en', { zh: '中', en: 'EN', ko: '한' })).toBe('EN');
    expect(getUiLocale('ko')).toBe('ko-KR');
    expect(getUiLocale('en')).toBe('en-US');
    expect(getUiLocale('zh')).toBe('zh-CN');
    expect(formatDate('2026-03-05T00:00:00Z', 'ko')).toBe(
      new Date('2026-03-05T00:00:00Z').toLocaleDateString('ko-KR', { year: 'numeric', month: '2-digit', day: '2-digit' }),
    );
  });

  it('returns Korean settings help for the ko locale', () => {
    const help = getSettingsHelpContent('settings.base.STOCK_LIST', undefined, 'ko');
    expect(help?.title).toMatch(/[가-힣]/);
    expect(getSettingsHelpContent('settings.unknown.KEY', 'fallback', 'ko')?.title).toBe('설정 도움말');
  });

  it('offers all three languages in the switcher and can select Korean', () => {
    window.localStorage.setItem(UI_LANGUAGE_STORAGE_KEY, 'zh');
    render(
      <UiLanguageProvider>
        <UiLanguageToggle />
      </UiLanguageProvider>,
    );

    fireEvent.click(screen.getByRole('button', { name: '切换界面语言' }));
    const options = screen.getAllByRole('menuitemradio');
    expect(options.map((option) => option.textContent)).toEqual(['中文', 'English', '한국어']);
    expect(screen.getByRole('menuitemradio', { name: '中文' })).toHaveAttribute('aria-checked', 'true');

    fireEvent.click(screen.getByRole('menuitemradio', { name: '한국어' }));

    expect(window.localStorage.getItem(UI_LANGUAGE_STORAGE_KEY)).toBe('ko');
    expect(document.documentElement.lang).toBe('ko');
    expect(screen.queryByRole('menu')).not.toBeInTheDocument();
    const koTrigger = screen.getByRole('button', { name: UI_TEXT.ko['language.toggle'] });
    expect(koTrigger).toHaveTextContent('한국어');

    fireEvent.click(koTrigger);
    expect(screen.getByRole('menuitemradio', { name: '한국어' })).toHaveAttribute('aria-checked', 'true');
    fireEvent.click(screen.getByRole('menuitemradio', { name: 'English' }));
    expect(window.localStorage.getItem(UI_LANGUAGE_STORAGE_KEY)).toBe('en');
    expect(screen.getByRole('button', { name: 'Switch UI language' })).toBeInTheDocument();
  });
});
