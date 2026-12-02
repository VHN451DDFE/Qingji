import { request } from './request.js'

export const overview = () => request('/statistics/overview')
