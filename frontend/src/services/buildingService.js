import { get, post } from './apiClient'
export const buildingService = { list: (params) => get('/buildings', { params }), get: (id) => get(`/buildings/${id}`), create: (body) => post('/buildings', body) }
