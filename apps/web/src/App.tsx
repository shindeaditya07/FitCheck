import { app, today } from "./copy";

export function App() {
  return (
    <>
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:bg-white focus:p-2 focus:text-black"
      >
        {app.skipToContent}
      </a>
      <header className="border-b border-neutral-200 px-4 py-3">
        <p className="text-lg font-semibold">{app.name}</p>
      </header>
      <main id="main" className="mx-auto max-w-xl px-4 py-6">
        <h1 className="text-2xl font-semibold">{today.title}</h1>
        <p className="mt-2 text-neutral-700">{today.intro}</p>
        <p className="mt-6 text-neutral-700">{today.empty}</p>
      </main>
    </>
  );
}
