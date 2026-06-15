import request from './request.js'

export function listDrivers() {
  return request.get('/drivers')
}

export function createDriver(data) {
  return request.post('/drivers', data)
}

export function updateDriver(id, data) {
  return request.put(`/drivers/${id}`, data)
}

export function deleteDriver(id) {
  return request.delete(`/drivers/${id}`)
}
