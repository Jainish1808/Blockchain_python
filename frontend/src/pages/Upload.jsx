import React, { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload as UploadIcon, File, AlertCircle, CheckCircle, Key } from 'lucide-react'
import { toast } from 'react-toastify'
import { useWallet } from '../contexts/WalletContext'
import { useAuth } from '../hooks/useAuth'
import { documentAPI } from '../services/api'

const Upload = () => {
  const [file, setFile] = useState(null)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadResult, setUploadResult] = useState(null)
  
  const { isConnected, getPublicKey } = useWallet()
  const { isAuthenticated, authenticate, isAuthenticating } = useAuth()

  const onDrop = (acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0])
      setUploadResult(null)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: false,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
      'image/*': ['.png', '.jpg', '.jpeg', '.gif'],
    }
  })

  const handleUpload = async (e) => {
    e.preventDefault()
    
    if (!isConnected) {
      toast.error('Please connect your wallet first')
      return
    }

    if (!isAuthenticated) {
      const success = await authenticate()
      if (!success) return
    }

    if (!file) {
      toast.error('Please select a file to upload')
      return
    }

    setIsUploading(true)
    try {
      // Get public key automatically from wallet
      const publicKey = await getPublicKey()
      
      const result = await documentAPI.upload(file, publicKey)
      setUploadResult(result)
      toast.success('Document uploaded successfully!')
      
      // Reset form
      setFile(null)
    } catch (error) {
      console.error('Upload error:', error)
      toast.error(error.response?.data?.detail || error.message || 'Upload failed')
    } finally {
      setIsUploading(false)
    }
  }

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <div className="text-center space-y-4">
        <UploadIcon className="h-16 w-16 text-primary-600 mx-auto" />
        <h1 className="text-3xl font-bold text-gray-900">Upload Document</h1>
        <p className="text-gray-600">
          Securely store your documents on the blockchain with encryption
        </p>
      </div>

      {!isConnected && (
        <div className="card bg-yellow-50 border-yellow-200">
          <div className="flex items-center space-x-3">
            <AlertCircle className="h-5 w-5 text-yellow-600" />
            <p className="text-yellow-800">Please connect your wallet to upload documents</p>
          </div>
        </div>
      )}

      <form onSubmit={handleUpload} className="space-y-6">
        {/* File Upload Area */}
        <div className="card">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
              isDragActive
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-300 hover:border-primary-400'
            }`}
          >
            <input {...getInputProps()} />
            {file ? (
              <div className="space-y-3">
                <File className="h-12 w-12 text-green-600 mx-auto" />
                <div>
                  <p className="font-medium text-gray-900">{file.name}</p>
                  <p className="text-sm text-gray-600">{formatFileSize(file.size)}</p>
                </div>
                <button
                  type="button"
                  onClick={(e) => {
                    e.stopPropagation()
                    setFile(null)
                  }}
                  className="text-sm text-red-600 hover:text-red-700"
                >
                  Remove file
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                <UploadIcon className="h-12 w-12 text-gray-400 mx-auto" />
                <div>
                  <p className="text-lg font-medium text-gray-900">
                    {isDragActive ? 'Drop the file here' : 'Drag & drop a file here'}
                  </p>
                  <p className="text-gray-600">or click to select a file</p>
                </div>
                <p className="text-sm text-gray-500">
                  Supports PDF, DOC, DOCX, TXT, and image files
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={!isConnected || isUploading || isAuthenticating}
          className="w-full btn-primary py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isAuthenticating
            ? 'Authenticating...'
            : isUploading
            ? 'Uploading...'
            : 'Upload Document'}
        </button>
      </form>

      {/* Upload Result */}
      {uploadResult && (
        <div className="card bg-green-50 border-green-200">
          <div className="flex items-start space-x-3">
            <CheckCircle className="h-6 w-6 text-green-600 mt-0.5" />
            <div className="space-y-2">
              <h3 className="font-semibold text-green-800">Upload Successful!</h3>
              <div className="space-y-1 text-sm text-green-700">
                <p><strong>Transaction Hash:</strong> {uploadResult.transaction_hash}</p>
                <p><strong>Block Number:</strong> {uploadResult.block_number}</p>
                <p><strong>File Hash:</strong> {uploadResult.file_hash}</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Upload