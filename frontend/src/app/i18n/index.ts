import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';

import enCommon from './locales/en/common.json';
import ptCommon from './locales/pt/common.json';
import esCommon from './locales/es/common.json';

import enAuth from './locales/en/auth.json';
import ptAuth from './locales/pt/auth.json';
import esAuth from './locales/es/auth.json';

import enDashboard from './locales/en/dashboard.json';
import ptDashboard from './locales/pt/dashboard.json';
import esDashboard from './locales/es/dashboard.json';

import enContent from './locales/en/content.json';
import ptContent from './locales/pt/content.json';
import esContent from './locales/es/content.json';

import enOnboarding from './locales/en/onboarding.json';
import ptOnboarding from './locales/pt/onboarding.json';
import esOnboarding from './locales/es/onboarding.json';

import enWorkspaces from './locales/en/workspaces.json';
import ptWorkspaces from './locales/pt/workspaces.json';
import esWorkspaces from './locales/es/workspaces.json';

import enSchedule from './locales/en/schedule.json';
import ptSchedule from './locales/pt/schedule.json';
import esSchedule from './locales/es/schedule.json';

import enIntegrations from './locales/en/integrations.json';
import ptIntegrations from './locales/pt/integrations.json';
import esIntegrations from './locales/es/integrations.json';

import enPerformance from './locales/en/performance.json';
import ptPerformance from './locales/pt/performance.json';
import esPerformance from './locales/es/performance.json';

import enApproval from './locales/en/approval.json';
import ptApproval from './locales/pt/approval.json';
import esApproval from './locales/es/approval.json';

import enSettings from './locales/en/settings.json';
import ptSettings from './locales/pt/settings.json';
import esSettings from './locales/es/settings.json';

import enBilling from './locales/en/billing.json';
import ptBilling from './locales/pt/billing.json';
import esBilling from './locales/es/billing.json';

import enIdeaBank from './locales/en/idea-bank.json';
import ptIdeaBank from './locales/pt/idea-bank.json';
import esIdeaBank from './locales/es/idea-bank.json';

import enCalendar from './locales/en/calendar.json';
import ptCalendar from './locales/pt/calendar.json';
import esCalendar from './locales/es/calendar.json';

import enLegal from './locales/en/legal.json';
import ptLegal from './locales/pt/legal.json';
import esLegal from './locales/es/legal.json';

import enConsent from './locales/en/consent.json';
import ptConsent from './locales/pt/consent.json';
import esConsent from './locales/es/consent.json';

import enPlanning from './locales/en/planning.json';
import ptPlanning from './locales/pt/planning.json';
import esPlanning from './locales/es/planning.json';

import enTour from './locales/en/tour.json';
import ptTour from './locales/pt/tour.json';
import esTour from './locales/es/tour.json';

import enApiErrors from './locales/en/apiErrors.json';
import ptApiErrors from './locales/pt/apiErrors.json';
import esApiErrors from './locales/es/apiErrors.json';

export const defaultNS = 'common';

export const resources = {
  en: { common: enCommon, auth: enAuth, dashboard: enDashboard, content: enContent, onboarding: enOnboarding, workspaces: enWorkspaces, schedule: enSchedule, integrations: enIntegrations, approval: enApproval, settings: enSettings, billing: enBilling, 'idea-bank': enIdeaBank, calendar: enCalendar, legal: enLegal, consent: enConsent, planning: enPlanning, tour: enTour, apiErrors: enApiErrors, performance: enPerformance },
  pt: { common: ptCommon, auth: ptAuth, dashboard: ptDashboard, content: ptContent, onboarding: ptOnboarding, workspaces: ptWorkspaces, schedule: ptSchedule, integrations: ptIntegrations, approval: ptApproval, settings: ptSettings, billing: ptBilling, 'idea-bank': ptIdeaBank, calendar: ptCalendar, legal: ptLegal, consent: ptConsent, planning: ptPlanning, tour: ptTour, apiErrors: ptApiErrors, performance: ptPerformance },
  es: { common: esCommon, auth: esAuth, dashboard: esDashboard, content: esContent, onboarding: esOnboarding, workspaces: esWorkspaces, schedule: esSchedule, integrations: esIntegrations, approval: esApproval, settings: esSettings, billing: esBilling, 'idea-bank': esIdeaBank, calendar: esCalendar, legal: esLegal, consent: esConsent, planning: esPlanning, tour: esTour, apiErrors: esApiErrors, performance: esPerformance },
} as const;

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources,
    defaultNS,
    fallbackLng: 'pt',
    load: 'languageOnly',
    supportedLngs: ['en', 'pt', 'es'],
    nonExplicitSupportedLngs: true,
    detection: {
      // Somente localStorage: idioma escolhido pelo usuário (ou o padrão 'pt')
      // deve persistir entre reloads, sem ser sobrescrito pelo idioma do navegador.
      order: ['localStorage'],
      lookupLocalStorage: 'i18nextLng',
      caches: ['localStorage'],
    },
    interpolation: {
      escapeValue: false,
    },
  });

export default i18n;
