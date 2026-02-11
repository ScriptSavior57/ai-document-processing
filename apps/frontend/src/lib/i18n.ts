import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import LanguageDetector from "i18next-browser-languagedetector";

// Import translation files directly
import enCommon from "@/locales/en/common.json";
import jaCommon from "@/locales/ja/common.json";
import enLogin from "@/locales/en/login.json";
import jaLogin from "@/locales/ja/login.json";
import enUsers from "@/locales/en/users.json";
import jaUsers from "@/locales/ja/users.json";
import enBuildings from "@/locales/en/buildings.json";
import jaBuildings from "@/locales/ja/buildings.json";
import enDiagrams from "@/locales/en/diagrams.json";
import jaDiagrams from "@/locales/ja/diagrams.json";
import enNavigation from "@/locales/en/navigation.json";
import jaNavigation from "@/locales/ja/navigation.json";
import enFigures from "@/locales/en/figures.json";
import jaFigures from "@/locales/ja/figures.json";
import enFloors from "@/locales/en/floors.json";
import jaFloors from "@/locales/ja/floors.json";
import enRooms from "@/locales/en/rooms.json";
import jaRooms from "@/locales/ja/rooms.json";
import enJobs from "@/locales/en/jobs.json";
import jaJobs from "@/locales/ja/jobs.json";
import enAnalyze from "@/locales/en/analyze.json";
import jaAnalyze from "@/locales/ja/analyze.json";
import enFiles from "@/locales/en/files.json";
import jaFiles from "@/locales/ja/files.json";
import enSummary from "@/locales/en/summary.json";
import jaSummary from "@/locales/ja/summary.json";
import enEquipments from "@/locales/en/equipments.json";
import jaEquipments from "@/locales/ja/equipments.json";
import enNotifications from "@/locales/en/notifications.json";
import jaNotifications from "@/locales/ja/notifications.json";

const resources = {
  en: {
    common: enCommon,
    login: enLogin,
    users: enUsers,
    buildings: enBuildings,
    diagrams: enDiagrams,
    navigation: enNavigation,
    figures: enFigures,
    floors: enFloors,
    rooms: enRooms,
    jobs: enJobs,
    analyze: enAnalyze,
    files: enFiles,
    summary: enSummary,
    equipments: enEquipments,
    notifications: enNotifications,
  },
  ja: {
    common: jaCommon,
    login: jaLogin,
    users: jaUsers,
    buildings: jaBuildings,
    diagrams: jaDiagrams,
    navigation: jaNavigation,
    figures: jaFigures,
    floors: jaFloors,
    rooms: jaRooms,
    jobs: jaJobs,
    analyze: jaAnalyze,
    files: jaFiles,
    summary: jaSummary,
    equipments: jaEquipments,
    notifications: jaNotifications,
  },
};

i18n
  // Detect user language
  .use(LanguageDetector)
  // Pass the i18n instance to react-i18next
  .use(initReactI18next)
  // Initialize i18next
  .init({
    // Resources
    resources,

    // Default to Japanese instead of English
    fallbackLng: "ja",

    // Available languages
    supportedLngs: ["en", "ja"],

    // Namespace configuration
    ns: [
      "common",
      "login",
      "users",
      "buildings",
      "folders",
      "diagrams",
      "navigation",
      "figures",
      "floors",
      "rooms",
      "jobs",
      "analyze",
      "files",
      "summary",
      "elements",
      "notifications",
    ],

    // Default namespace
    defaultNS: "common",

    // Language detection options
    detection: {
      // Order of language detection methods - prioritize browser language
      order: ["navigator", "localStorage"],

      // Local storage key
      lookupLocalStorage: "app_language",

      // Cache user language
      caches: ["localStorage"],

      // Convert browser language codes to supported languages
      convertDetectedLanguage: (lng: string) => {
        // If browser language starts with 'ja', use Japanese
        if (lng.toLowerCase().startsWith("ja")) {
          return "ja";
        }
        // If browser language starts with 'en', use English
        if (lng.toLowerCase().startsWith("en")) {
          return "en";
        }

        // Default to Japanese for unsupported languages
        return "ja";
      },
    },

    // Interpolation options
    interpolation: {
      escapeValue: false, // React already escapes values
    },

    // React options
    react: {
      useSuspense: false, // Disable suspense for SSR compatibility
    },

    // Debug mode (disable in production)
    debug: false,
  });

// Save language changes to localStorage and cookies
i18n.on("languageChanged", (lng: string) => {
  if (typeof window !== "undefined") {
    localStorage.setItem("app_language", lng);
    // Also set cookie for middleware access
    document.cookie = `app_language=${lng}; path=/; max-age=31536000`; // 1 year
  }
});

export default i18n;
