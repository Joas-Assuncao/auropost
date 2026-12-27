import { useState } from 'react';
import { Sidebar } from '@components/layout/sidebar';
import { TopBar } from '@components/layout/top-bar';
import { useBrandProfileModel } from './model';
import { BrandProfileView } from './view';

export function BrandProfilePage() {
  const model = useBrandProfileModel();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="min-h-screen bg-surface-container-lowest">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <TopBar hasUnreadNotifications={false} onMenuClick={() => setSidebarOpen(true)} />

      <main className="lg:ml-64 mt-16 p-4 sm:p-6 lg:p-8 min-h-[calc(100vh-4rem)] overflow-y-auto">
        <div className="max-w-3xl mx-auto">
          <div className="mb-8">
            <h1 className="text-2xl sm:text-3xl font-headline italic text-on-surface">
              Perfil da Marca
            </h1>
            <p className="text-on-surface-variant mt-1 text-sm">
              Todas as informações configuradas durante o onboarding
            </p>
          </div>

          <BrandProfileView {...model} />
        </div>
      </main>
    </div>
  );
}
