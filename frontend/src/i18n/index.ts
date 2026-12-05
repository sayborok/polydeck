import { useStudioStore } from "../store/useStudioStore";
import { en, TranslationKey } from "./en";
import { tr } from "./tr";
import { es } from "./es";
import { ru } from "./ru";

export type Locale = "en" | "tr" | "es" | "ru";
export type { TranslationKey };

export const LOCALES: { code: Locale; label: string; short: string }[] = [
  { code: "en", label: "English", short: "EN" },
  { code: "tr", label: "Türkçe", short: "TR" },
  { code: "es", label: "Español", short: "ES" },
  { code: "ru", label: "Русский", short: "RU" },
];

const DICTIONARIES: Record<Locale, Record<TranslationKey, string>> = {
  en,
  tr,
  es,
  ru,
};

export function detectInitialLocale(): Locale {
  try {
    const saved = localStorage.getItem("polydeck_locale") as Locale | null;
    if (saved && saved in DICTIONARIES) return saved;
  } catch {
    // ignore
  }
  const nav = (typeof navigator !== "undefined" ? navigator.language : "en").toLowerCase();
  if (nav.startsWith("tr")) return "tr";
  if (nav.startsWith("es")) return "es";
  if (nav.startsWith("ru")) return "ru";
  return "en";
}

export function translate(
  locale: Locale,
  key: TranslationKey,
  vars?: Record<string, string | number>
): string {
  const dict = DICTIONARIES[locale] || en;
  let text: string = dict[key] ?? en[key] ?? key;
  if (vars) {
    for (const [k, v] of Object.entries(vars)) {
      text = text.replace(new RegExp(`\\{${k}\\}`, "g"), String(v));
    }
  }
  return text;
}

export function useT() {
  const locale = useStudioStore((s) => s.locale);
  return (key: TranslationKey, vars?: Record<string, string | number>) =>
    translate(locale, key, vars);
}
