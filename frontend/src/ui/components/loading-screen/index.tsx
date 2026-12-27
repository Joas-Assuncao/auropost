export function LoadingScreen() {
  return (
    <div className="min-h-screen w-full flex flex-col items-center justify-center bg-background">
      <div className="flex flex-col items-center gap-5">
        <img src="/Icon.svg" alt="Auropost" className="h-12 w-12" />
        <div className="h-5 w-5 animate-spin rounded-full border-2 border-outline-variant border-t-indigo-500" />
      </div>
    </div>
  );
}
