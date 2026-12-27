import { useTranslation } from 'react-i18next';
import { Badge } from '@components/badge';

export function ComingSoonBadge() {
  const { t } = useTranslation('onboarding');
  return (
    <Badge variant="outline" size="sm">
      {t('step4.comingSoon')}
    </Badge>
  );
}
