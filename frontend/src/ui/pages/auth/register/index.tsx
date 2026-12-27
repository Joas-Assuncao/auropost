import { RegisterView } from './view';
import { useRegisterModel } from './model';

export function RegisterPage() {
  const model = useRegisterModel();
  return <RegisterView {...model} />;
}
