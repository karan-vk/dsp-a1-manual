/** MiniSearch options shared by scripts/build-data.ts (index build) and the client (index load). Keep in sync by importing. */
export const SEARCH_FIELDS = ['title', 'subtitle', 'text', 'keywords'];
export const SEARCH_STORE = ['id', 'type', 'title', 'subtitle', 'url'];
export const SEARCH_OPTIONS = {
  fields: SEARCH_FIELDS,
  storeFields: SEARCH_STORE,
  idField: 'id',
};
export const SEARCH_QUERY_OPTIONS = {
  boost: { title: 3, keywords: 2, subtitle: 1.2 },
  prefix: true,
  fuzzy: (term: string) => (term.length > 4 ? 0.15 : false),
  combineWith: 'AND' as const,
};
