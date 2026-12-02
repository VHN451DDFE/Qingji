import { request } from './request.js'

export const listNotes = search => request(`/notes${search ? `?search=${encodeURIComponent(search)}` : ''}`)
export const createNote = data => request('/notes', { method: 'POST', data })
export const updateNote = (id, data) => request(`/notes/${id}`, { method: 'PATCH', data })
export const deleteNote = id => request(`/notes/${id}`, { method: 'DELETE' })
