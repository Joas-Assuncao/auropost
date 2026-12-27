import { useSettingsPageModel } from './model';
import { SettingsView } from './view';

export function SettingsPage() {
  const model = useSettingsPageModel();
  return <SettingsView {...model} />;
}
