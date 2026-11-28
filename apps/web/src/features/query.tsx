import { Card } from '@/components/ui/card';
export async function getJson(path: string, signal: AbortSignal): Promise<unknown> {
  const res = await fetch('/api/' + path, { signal });
  if (!res.ok)
    throw new Error(
      res.status === 503
        ? 'The official dataset is awaiting ingestion.'
        : 'Could not load official evidence.',
    );
  return res.json();
}
export function LoadState({ error, retry }: { error: Error | null; retry: () => void }) {
  return (
    <Card className="detail" role="status">
      {error ? (
        <>
          <h2>Evidence unavailable</h2>
          <p>{error.message}</p>
          <button className="action" onClick={retry}>
            Try again
          </button>
        </>
      ) : (
        'Loading official evidence…'
      )}
    </Card>
  );
}
