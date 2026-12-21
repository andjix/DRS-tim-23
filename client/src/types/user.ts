// Types that mirror User.to_dict() and the /api/auth answers on the Engine.

export type Role = 'hiker' | 'author' | 'admin'

export type Gender = 'male' | 'female'

export const GENDER_LABELS: Record<Gender, string> = {
  male: 'Muški',
  female: 'Ženski',
}

export type User = {
  id: number
  first_name: string
  last_name: string
  email: string
  birth_date: string
  gender: Gender
  country: string
  street: string
  street_number: string
  role: Role
  image_url: string | null
  created_at: string
}

// Answer of login and refresh-role.
export type AuthResult = {
  token: string
  user: User
}

// Body of the registration request.
export type RegisterInput = {
  first_name: string
  last_name: string
  email: string
  password: string
  birth_date: string
  gender: Gender
  country: string
  street: string
  street_number: string
}
