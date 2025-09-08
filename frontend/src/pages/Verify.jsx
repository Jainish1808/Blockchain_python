import React, { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { CheckCircle, XCircle, File, Upload, AlertTriangle, Hash, User, Calendar } from 'lucide-react'
import { toast } from 'react-toastify'
import { documentAPI } from '../services/api'

const Verify = () => {
  const [file, setFile] = useState(null)
  const [isVerifying, setIsVerifying] = useState(false)
  const [verificationResult, setVerificationResult] = useState(null)
  const [tamperResult, setTamperResult] = useState(null)

  const onDrop = (acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0])
      setVerificationResult(null)
      setTamperResult(null)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: false,
  })

  const handleVerify = async (e) => {
    e.preventDefault()
    
    if (!file) {
      toast.error('Please select a file to verify')
      return
    }

    setIsVerifying(true)
    try {
      const result = await documentAPI.verify(file)
      setVerificationResult(result)
      
      if (result.verified) {
        toast.success('Document verified successfully!')
      } else {
        toast.warning('Document not found on blockchain')
      }
    } catch (error) {
      console.error('Verification error:', error)
      toast.error('Verification failed')
    } finally {
      setIsVerifying(false)
    }
  }

  const handleTamperTest = async () => {
    if (!file) {
      toast.error('Please select a file first')
      return
    }

    try {
      const result = await documentAPI.remine(file)
      setTamperResult(result)
      toast.info('Tamper detection test completed')
    } catch (error) {
      console.error('Tamper test error:', error)
      toast.error('Tamper test failed')
    }
  }

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp * 1000).toLocaleString()
  }

  const formatAddress = (address) => {
    return `${address.slice(0, 6)}...${address.slice(-4)}`
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <div className="text-center space-y-4">
        <CheckCircle className="h-16 w-16 text-primary-600 mx-auto" />
        <h1 className="text-3xl font-bold text-gray-900">Verify Document</h1>
        <p className="text-gray-600">
          Check if a document exists on the blockchain and verify its authenticity
        </p>
      </div>

      <form onSubmit={handleVerify} className="space-y-6">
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
                <Upload className="h-12 w-12 text-gray-400 mx-auto" />
                <div>
                  <p className="text-lg font-medium text-gray-900">
                    {isDragActive ? 'Drop the file here' : 'Drag & drop a file here'}
                  </p>
                  <p className="text-gray-600">or click to select a file</p>
                </div>
                <p className="text-sm text-gray-500">
                  Any file type is supported for verification
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex space-x-4">
          <button
            type="submit"
            disabled={!file || isVerifying}
            className="flex-1 btn-primary py-3 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isVerifying ? 'Verifying...' : 'Verify Document'}
          </button>
          
          <button
            type="button"
            onClick={handleTamperTest}
            disabled={!file}
            className="btn-secondary py-3 px-6 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Test Tampering
          </button>
        </div>
      </form>

      {/* Verification Result */}
      {verificationResult && (
        <div className={`card ${verificationResult.verified ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'}`}>
          <div className="flex items-start space-x-3">
            {verificationResult.verified ? (
              <CheckCircle className="h-6 w-6 text-green-600 mt-0.5" />
            ) : (
              <XCircle className="h-6 w-6 text-red-600 mt-0.5" />
            )}
            <div className="space-y-3 flex-1">
              <h3 className={`font-semibold ${verificationResult.verified ? 'text-green-800' : 'text-red-800'}`}>
                {verificationResult.verified ? 'Document Verified!' : 'Document Not Found'}
              </h3>
              
              {verificationResult.verified ? (
                <div className="space-y-3">
                  <p className="text-green-700">
                    This document exists on the blockchain and is authentic.
                  </p>
                  
                  <div className="grid gap-3">
                    <div className="flex items-center space-x-2">
                      <Hash className="h-4 w-4 text-green-600" />
                      <span className="text-sm font-medium text-green-700">File Hash:</span>
                      <span className="text-sm font-mono bg-green-100 px-2 py-1 rounded">
                        {verificationResult.file_hash}
                      </span>
                    </div>
                    
                    <div className="flex items-center space-x-2">
                      <User className="h-4 w-4 text-green-600" />
                      <span className="text-sm font-medium text-green-700">Owner:</span>
                      <span className="text-sm font-mono bg-green-100 px-2 py-1 rounded">
                        {formatAddress(verificationResult.owner)}
                      </span>
                    </div>
                    
                    <div className="flex items-center space-x-2">
                      <Calendar className="h-4 w-4 text-green-600" />
                      <span className="text-sm font-medium text-green-700">Upload Time:</span>
                      <span className="text-sm bg-green-100 px-2 py-1 rounded">
                        {formatTimestamp(verificationResult.timestamp)}
                      </span>
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <span className="text-sm font-medium text-green-700">Encrypted Metadata:</span>
                    <div className="bg-green-100 p-3 rounded-lg">
                      <p className="text-xs font-mono text-green-600 break-all">
                        {verificationResult.encrypted_metadata.slice(0, 100)}...
                      </p>
                    </div>
                  </div>
                </div>
              ) : (
                <p className="text-red-700">
                  {verificationResult.message || 'This document was not found on the blockchain.'}
                </p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Tamper Test Result */}
      {tamperResult && (
        <div className="card bg-yellow-50 border-yellow-200">
          <div className="flex items-start space-x-3">
            <AlertTriangle className="h-6 w-6 text-yellow-600 mt-0.5" />
            <div className="space-y-3">
              <h3 className="font-semibold text-yellow-800">Tamper Detection Test</h3>
              <p className="text-yellow-700">{tamperResult.message}</p>
              
              <div className="grid gap-2">
                <div className="flex items-center space-x-2">
                  <span className="text-sm font-medium text-yellow-700">Original Hash:</span>
                  <span className="text-sm font-mono bg-yellow-100 px-2 py-1 rounded">
                    {tamperResult.original_hash}
                  </span>
                </div>
                
                <div className="flex items-center space-x-2">
                  <span className="text-sm font-medium text-yellow-700">Tampered Hash:</span>
                  <span className="text-sm font-mono bg-yellow-100 px-2 py-1 rounded">
                    {tamperResult.tampered_hash}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Info Card */}
      <div className="card bg-blue-50 border-blue-200">
        <div className="space-y-3">
          <h3 className="font-semibold text-blue-800">How Verification Works</h3>
          <ul className="text-sm text-blue-700 space-y-1">
            <li>• The file is hashed using SHA-256 cryptographic algorithm</li>
            <li>• The hash is searched on the blockchain</li>
            <li>• If found, the document is verified as authentic and unmodified</li>
            <li>• Any change to the file will result in a different hash</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default Verify