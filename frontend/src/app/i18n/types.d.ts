import 'i18next';
import type enCommon from './locales/en/common.json';
import type enAuth from './locales/en/auth.json';
import type enDashboard from './locales/en/dashboard.json';
import type enWorkspaces from './locales/en/workspaces.json';
import type enContent from './locales/en/content.json';
import type enSchedule from './locales/en/schedule.json';
import type enIntegrations from './locales/en/integrations.json';
import type enApproval from './locales/en/approval.json';
import type enSettings from './locales/en/settings.json';
import type enOnboarding from './locales/en/onboarding.json';
import type enBilling from './locales/en/billing.json';
import type enCalendar from './locales/en/calendar.json';
import type enIdeaBank from './locales/en/idea-bank.json';
import type enLegal from './locales/en/legal.json';
import type enConsent from './locales/en/consent.json';
import type enPlanning from './locales/en/planning.json';
import type enTour from './locales/en/tour.json';
import type enApiErrors from './locales/en/apiErrors.json';
import type enPerformance from './locales/en/performance.json';

declare module 'i18next' {
  interface CustomTypeOptions {
    defaultNS: 'common';
    resources: {
      common: typeof enCommon;
      auth: typeof enAuth;
      dashboard: typeof enDashboard;
      workspaces: typeof enWorkspaces;
      content: typeof enContent;
      schedule: typeof enSchedule;
      integrations: typeof enIntegrations;
      approval: typeof enApproval;
      settings: typeof enSettings;
      onboarding: typeof enOnboarding;
      billing: typeof enBilling;
      calendar: typeof enCalendar;
      'idea-bank': typeof enIdeaBank;
      legal: typeof enLegal;
      consent: typeof enConsent;
      planning: typeof enPlanning;
      tour: typeof enTour;
      apiErrors: typeof enApiErrors;
      performance: typeof enPerformance;
    };
  }
}
