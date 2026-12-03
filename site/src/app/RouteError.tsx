import { isRouteErrorResponse, Link, useRouteError } from 'react-router';
import { Button, Callout, Page, PageHeader } from '../ui/index.ts';

/** Shown for unknown URLs and for errors thrown while rendering a route. */
export function RouteError() {
  const err = useRouteError();
  const notFound = isRouteErrorResponse(err) && err.status === 404;
  if (!notFound) console.error(err);
  return (
    <Page>
      <PageHeader eyebrow={notFound ? '404' : 'Error'} title={notFound ? 'This page does not exist' : 'Something went wrong on this page'}
        lede={notFound ? 'The link may be out of date. Everything in the manual is reachable from the sidebar and from search (⌘K).' : 'The rest of the manual still works. Reloading usually fixes a failed download.'} />
      {!notFound && (
        <Callout tone="danger" title="Details:">
          <span className="mono">{err instanceof Error ? err.message : String(err)}</span>
        </Callout>
      )}
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        <Button to="/" variant="primary">Back to the bench</Button>
        {!notFound && <Button onClick={() => window.location.reload()}>Reload</Button>}
        <Link to="/original" style={{ alignSelf: 'center', color: 'var(--signal)' }}>Original manual</Link>
      </div>
    </Page>
  );
}

export function NotFound() {
  return (
    <Page>
      <PageHeader eyebrow="404" title="This page does not exist" lede="The link may be out of date. Everything in the manual is reachable from the sidebar and from search (⌘K)." />
      <div>
        <Button to="/" variant="primary">Back to the bench</Button>
      </div>
    </Page>
  );
}
