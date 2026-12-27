import { useParams, useNavigate } from '@tanstack/react-router';
import { useInvitePreview } from '@services/organization/hooks/use-invite-preview';
import { useAcceptInvite } from '@services/organization/hooks/use-accept-invite';
import { useAuth } from '@services/auth/hooks/use-auth';
import { useState } from 'react';
import { Button } from '@components/button';

export function InviteAcceptPage() {
  const { token } = useParams({ from: '/invite/$token' });
  const navigate = useNavigate();
  const { user } = useAuth();
  const { preview, isLoading, error } = useInvitePreview(token);
  const acceptInvite = useAcceptInvite();
  const [acceptError, setAcceptError] = useState<string | null>(null);

  const onAccept = async () => {
    setAcceptError(null);
    try {
      await acceptInvite.mutateAsync(token);
      navigate({ to: '/settings' });
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status;
      if (status === 403) {
        setAcceptError('O e-mail da sua conta não corresponde ao e-mail do convite.');
      } else if (status === 410) {
        setAcceptError('Este convite expirou, foi revogado ou já foi aceito.');
      } else {
        setAcceptError('Falha ao aceitar o convite. Tente novamente.');
      }
    }
  };

  return (
    <div className="min-h-screen bg-surface-container-lowest flex items-center justify-center p-4">
      <div className="w-full max-w-md rounded-2xl border border-outline-variant bg-surface-container-low/60 backdrop-blur-xl p-8">
        <div className="mb-6">
          <img src="/Logotype.svg" alt="Auropost" className="h-8 w-auto mb-6" />
          <h1 className="text-xl font-headline italic text-on-surface">Convite para organização</h1>
        </div>

        {isLoading && (
          <div role="status" className="flex items-center gap-3 text-sm text-on-surface-variant">
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-outline-variant border-t-primary" />
            <span>Carregando...</span>
          </div>
        )}

        {error && (
          <div role="alert" className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
            Convite não encontrado ou inválido.
          </div>
        )}

        {preview && (
          <div className="space-y-4">
            {preview.status !== 'pending' && (
              <div role="alert" className="rounded-lg border border-yellow-800 bg-yellow-950/50 px-4 py-3 text-sm text-yellow-400">
                {preview.status === 'expired' && 'Este convite expirou.'}
                {preview.status === 'revoked' && 'Este convite foi revogado.'}
                {preview.status === 'accepted' && 'Este convite já foi aceito.'}
              </div>
            )}

            <div className="space-y-3 text-sm">
              <div>
                <p className="text-xs text-on-surface-variant uppercase tracking-wider">Organização</p>
                <p className="text-on-surface font-medium">{preview.organization_name}</p>
              </div>
              <div>
                <p className="text-xs text-on-surface-variant uppercase tracking-wider">Convidado para</p>
                <p className="text-on-surface">{preview.email}</p>
              </div>
              <div>
                <p className="text-xs text-on-surface-variant uppercase tracking-wider">Função</p>
                <p className="text-on-surface">{preview.role}</p>
              </div>
            </div>

            {acceptError && (
              <div role="alert" className="rounded-lg border border-red-800 bg-red-950/50 px-4 py-3 text-sm text-red-400">
                {acceptError}
              </div>
            )}

            {preview.status === 'pending' && (
              <>
                {!user ? (
                  <div className="space-y-3">
                    <p className="text-sm text-on-surface-variant">
                      Para aceitar este convite, faça login ou crie uma conta com o e-mail{' '}
                      <strong className="text-on-surface">{preview.email}</strong>.
                    </p>
                    <div className="flex gap-3">
                      <Button
                        type="button"
                        variant="primary"
                        className="flex-1"
                        onClick={() =>
                          navigate({ to: '/login', search: { returnTo: `/invite/${token}` } as never })
                        }
                      >
                        Fazer login
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        className="flex-1"
                        onClick={() =>
                          navigate({ to: '/register', search: { returnTo: `/invite/${token}` } as never })
                        }
                      >
                        Criar conta
                      </Button>
                    </div>
                  </div>
                ) : (
                  <Button
                    type="button"
                    variant="primary"
                    className="w-full"
                    isLoading={acceptInvite.isPending}
                    disabled={acceptInvite.isPending}
                    onClick={onAccept}
                  >
                    {acceptInvite.isPending ? 'Aceitando...' : 'Aceitar convite'}
                  </Button>
                )}
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
