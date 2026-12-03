/** Absolute URL for a file under public/, honouring the deploy base path. */
export const BASE = import.meta.env.BASE_URL.endsWith('/') ? import.meta.env.BASE_URL : `${import.meta.env.BASE_URL}/`;
export const asset = (path: string) => `${BASE}${path.replace(/^\//, '')}`;
