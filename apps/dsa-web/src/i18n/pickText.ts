import type { UiLanguage } from './uiText';

export type LocalizedText<T = string> = { zh: T; en: T; ko?: T };

/**
 * Pick the display value for the given UI language.
 * Korean falls back to English when no Korean value is provided.
 */
export function pickText<T = string>(language: UiLanguage | string | null | undefined, text: LocalizedText<T>): T {
  if (language === 'ko') {
    return text.ko ?? text.en;
  }
  if (language === 'en') {
    return text.en;
  }
  return text.zh;
}

/** Intl locale tag for a UI language. */
export function getUiLocale(language: UiLanguage | string | null | undefined): string {
  if (language === 'en') {
    return 'en-US';
  }
  if (language === 'ko') {
    return 'ko-KR';
  }
  return 'zh-CN';
}
