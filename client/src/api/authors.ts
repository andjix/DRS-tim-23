import type { TopAuthorList } from '../types/author'
import { apiFetch } from './client'

export function getTopAuthors(): Promise<TopAuthorList> {
  return apiFetch<TopAuthorList>('/api/authors/top')
}
