export function ErrorMessage({ children }: { children: string }) {
  return (
    <p role="alert" className="rounded-lg bg-person/10 px-4 py-3 text-person">
      {children}
    </p>
  );
}
