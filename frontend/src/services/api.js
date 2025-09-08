import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add auth token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const authAPI = {
  getNonce: async (publicAddress) => {
    const response = await api.get(`/auth/nonce?publicAddress=${publicAddress}`)
    return response.data
  },

  login: async (publicAddress, signature) => {
    const response = await api.post('/auth/login', {
      publicAddress,
      signature,
    })
    return response.data
  },
}

export const documentAPI = {
  upload: async (file, publicKey) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('public_key', publicKey)

    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  getMyDocuments: async () => {
    const response = await api.get('/my-docs')
    return response.data
  },

  verify: async (file) => {
    const formData = new FormData()
    formData.append('file', file)

    const response = await api.post('/verify', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  remine: async (file) => {
    const formData = new FormData()
    formData.append('file', file)

    const response = await api.post('/remine', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}

export default api