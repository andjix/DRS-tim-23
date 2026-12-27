import { useEffect, useState } from 'react'
import { ApiError } from '../api/client'
import { getFollowState, setFollowing, type FollowState } from '../api/follows'
import { useAuth } from '../context/AuthContext'

// Follow or unfollow a trail; only for logged-in users.
export default function FollowButton({ trailId }: { trailId: number }) {
    const { user } = useAuth()
    const loggedIn = user !== null
    const [state, setState] = useState<FollowState | null>(null)
    const [error, setError] = useState<string | null>(null)
    const [busy, setBusy] = useState(false)

    useEffect(() => {
        if (!loggedIn) {
            return
        }
        let ignore = false
        getFollowState(trailId)
            .then((result) => {
                if (!ignore) {
                    setState(result)
                }
            })
            .catch(() => {
                if (!ignore) {
                    setError('Praćenje trenutno nije dostupno')
                }
            })
        return () => {
            ignore = true
        }
    }, [trailId, loggedIn])

    async function handleClick() {
        if (state === null) {
            return
        }
        setBusy(true)
        setError(null)
        try {
            setState(await setFollowing(trailId, !state.following))
        } catch (reason) {
            setError(reason instanceof ApiError ? reason.message : 'Akcija nije uspela')
        } finally {
            setBusy(false)
        }
    }

    if (!loggedIn) {
        return null
    }

    return (
        <p>
            {state !== null && (
                <>
                    <button type="button" onClick={handleClick} disabled={busy}>
                        {state.following ? 'Prestani da pratiš' : 'Prati stazu'}
                    </button>{' '}
                    <span className="muted">Pratilaca: {state.followers}</span>
                </>
            )}
            {error !== null && <span className="error"> {error}</span>}
        </p>
    )
}