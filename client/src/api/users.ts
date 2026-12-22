import type { RegisterInput, User } from '../types/user'
import { apiFetch } from './client'

// Calls of the profile routes on the Engine (/api/users/me).

// Profile edit sends the registration fields without the password.
export type ProfileInput = Omit<RegisterInput, 'password'>

export function getMe(): Promise<User> {
    return apiFetch<User>('/api/users/me')
}

export function updateMe(data: ProfileInput): Promise<User> {
    return apiFetch<User>('/api/users/me', { method: 'PUT', body: JSON.stringify(data) })
}

export function setProfileImage(imagePath: string | null): Promise<User> {
    return apiFetch<User>('/api/users/me/image', { method: 'PUT', body: JSON.stringify({ image_path: imagePath }) })
}