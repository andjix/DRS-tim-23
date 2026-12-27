import { apiFetch } from './client'

// Calls of the follow routes on the Engine (/api/trails/<id>/follow).

export type FollowState = {
    following: boolean
    followers: number
}

export function getFollowState(trailId: number): Promise<FollowState> {
    return apiFetch<FollowState>(`/api/trails/${trailId}/follow`)
}

export function setFollowing(trailId: number, follow: boolean): Promise<FollowState> {
    return apiFetch<FollowState>(`/api/trails/${trailId}/follow`, { method: follow ? 'POST' : 'DELETE' })
}