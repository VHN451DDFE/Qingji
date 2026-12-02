import { request } from './request.js'

export const listTasks = (status, dueDate) => {
  const params = []
  if (status) params.push(`status=${status}`)
  if (dueDate) params.push(`due_date=${dueDate}`)
  return request(`/tasks${params.length ? `?${params.join('&')}` : ''}`)
}
export const createTask = data => request('/tasks', { method: 'POST', data })
export const updateTask = (id, data) => request(`/tasks/${id}`, { method: 'PATCH', data })
export const deleteTask = id => request(`/tasks/${id}`, { method: 'DELETE' })
export const completeTask = id => request(`/tasks/${id}/complete`, { method: 'POST' })
export const reopenTask = id => request(`/tasks/${id}/reopen`, { method: 'POST' })
