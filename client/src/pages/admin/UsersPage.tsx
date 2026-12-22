import { useEffect, useState, type FormEvent } from 'react'
import { deleteUser, getUsers, type UserPage } from '../../api/admin'
import { ApiError } from '../../api/client'
import type { Role, User } from '../../types/user'

const ROLE_LABELS: Record<Role, string> = {
    hiker: 'Planinar',
    author: 'Autor',
    admin: 'Administrator',
}

const ROLES = Object.keys(ROLE_LABELS) as Role[]

// Admin only (protected in App.tsx): list, search and delete user accounts.
export default function UsersPage() {
    const [text, setText] = useState('')
    const [search, setSearch] = useState('')
    const [role, setRole] = useState<Role | ''>('')
    const [page, setPage] = useState(1)
    // Changed after a delete, so the list is loaded again.
    const [version, setVersion] = useState(0)
    const [data, setData] = useState<UserPage | null>(null)
    const [error, setError] = useState<string | null>(null)

    useEffect(() => {
        let ignore = false
        getUsers(search, role, page)
            .then((result) => {
                if (!ignore) {
                    setData(result)
                }
            })
            .catch(() => {
                if (!ignore) {
                    setError('Korisnici ne mogu da se učitaju')
                }
            })
        return () => {
            ignore = true
        }
    }, [search, role, page, version])

    function handleSearch(event: FormEvent) {
        event.preventDefault()
        setError(null)
        setSearch(text.trim())
        setPage(1)
    }

    async function handleDelete(user: User) {
        const name = `${user.first_name} ${user.last_name}`
        if (!window.confirm(`Obrisati nalog korisnika ${name}? Brišu se i njegove staze i komentari.`)) {
            return
        }
        setError(null)
        try {
            await deleteUser(user.id)
            // The last user of a page was deleted: go one page back.
            if (data !== null && data.items.length === 1 && page > 1) {
                setPage(page - 1)
            }
            setVersion((current) => current + 1)
        } catch (reason) {
            setError(reason instanceof ApiError ? reason.message : 'Nalog nije obrisan')
        }
    }

    return (
        <>
            <h2>Korisnici</h2>
            <form className="actions" onSubmit={handleSearch}>
                <input value={text} placeholder="Ime ili email" onChange={(e) => setText(e.target.value)} />
                <select
                    value={role}
                    onChange={(e) => {
                        setRole(e.target.value as Role | '')
                        setPage(1)
                    }}
                >
                    <option value="">Sve uloge</option>
                    {ROLES.map((value) => (
                        <option key={value} value={value}>
                            {ROLE_LABELS[value]}
                        </option>
                    ))}
                </select>
                <button type="submit">Pretraži</button>
            </form>

            {error !== null && <p className="error">{error}</p>}
            {data === null && error === null && <p>Učitavam korisnike…</p>}

            {data !== null && (
                <>
                    <p className="muted">Ukupno: {data.total}</p>
                    <table className="table">
                        <thead>
                            <tr>
                                <th>Ime i prezime</th>
                                <th>Email</th>
                                <th>Uloga</th>
                                <th></th>
                            </tr>
                        </thead>
                        <tbody>
                            {data.items.map((user) => (
                                <tr key={user.id}>
                                    <td>
                                        {user.first_name} {user.last_name}
                                    </td>
                                    <td>{user.email}</td>
                                    <td>{ROLE_LABELS[user.role]}</td>
                                    <td>
                                        {user.role !== 'admin' && (
                                            <button type="button" className="danger" onClick={() => void handleDelete(user)}>
                                                Obriši
                                            </button>
                                        )}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>

                    {data.pages > 1 && (
                        <div className="pagination">
                            <button type="button" disabled={page <= 1} onClick={() => setPage(page - 1)}>
                                Prethodna
                            </button>
                            <span>
                                Strana {data.page} od {data.pages}
                            </span>
                            <button type="button" disabled={page >= data.pages} onClick={() => setPage(page + 1)}>
                                Sledeća
                            </button>
                        </div>
                    )}
                </>
            )}
        </>
    )
}