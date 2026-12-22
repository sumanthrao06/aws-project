import { get } from './apiClient'
export const sensorService = { list: (params) => get('/sensors', { params }), get: (id) => get(`/sensors/${id}`) }
