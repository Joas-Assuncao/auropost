import { LoginView } from './view';
import { useLoginModel } from './model';

export function LoginPage() {
  const model = useLoginModel();
  return <LoginView {...model} />;
}
