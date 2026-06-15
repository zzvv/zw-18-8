import request from './request.js'

export function listExpenses(params) {
  return request.get('/expenses', { params })
}

export function createExpense(data) {
  return request.post('/expenses', data)
}
