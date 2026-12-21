import { API_URL } from '../api/client'
import type { TrailComment } from '../types/trail'

type Props = {
  comments: TrailComment[]
}

// Comments of a trail, the newest first (the Engine already sorts them).
export default function CommentList({ comments }: Props) {
  if (comments.length === 0) {
    return <p className="muted">Još nema komentara.</p>
  }

  return (
    <ul className="comments">
      {comments.map((comment) => (
        <li key={comment.id} className="comment">
          <strong>{comment.title}</strong>
          <p>{comment.text}</p>
          {comment.image_url !== null && (
            <img src={`${API_URL}${comment.image_url}`} alt={comment.title} className="comment-image" />
          )}
          <small className="muted">
            {comment.user.first_name} {comment.user.last_name},{' '}
            {new Date(comment.created_at).toLocaleString('sr-Latn-RS')}
          </small>
        </li>
      ))}
    </ul>
  )
}
