import { request } from './request.js'

export const listHabits = () => request('/habits')
export const createHabit = data => request('/habits', { method: 'POST', data })
export const updateHabit = (id, data) => request(`/habits/${id}`, { method: 'PATCH', data })
export const deleteHabit = id => request(`/habits/${id}`, { method: 'DELETE' })
export const checkIn = id => request(`/habits/${id}/check-in`, { method: 'POST' })
export const cancelCheckIn = id => request(`/habits/${id}/check-in`, { method: 'DELETE' })
export const habitRecords = id => request(`/habits/${id}/records`)
