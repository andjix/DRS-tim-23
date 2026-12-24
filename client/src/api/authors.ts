import type { AuthorProfile, TopAuthorList } from '../types/author'
import { apiFetch } from './client'

export function getTopAuthors(): Promise<TopAuthorList> {
  return apiFetch<TopAuthorList>('/api/authors/top')
}

export function getAuthor(id: number): Promise<AuthorProfile> {
  return apiFetch<AuthorProfile>(`/api/authors/${id}`)
}
