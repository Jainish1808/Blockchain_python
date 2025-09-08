import React from 'react'
import { Link } from 'react-router-dom'
import { Shield, Upload, FileText, CheckCircle, Lock, Zap, Globe } from 'lucide-react'

const Home = () => {
  const features = [
    {
      icon: Lock,
      title: 'Secure Encryption',
      description: 'Your documents are encrypted with advanced cryptography before storage'
    },
    {
      icon: Shield,
      title: 'Blockchain Verified',
      description: 'Document integrity is guaranteed by blockchain immutability'
    },
    {
      icon: Zap,
      title: 'Fast Verification',
      description: 'Instantly verify document authenticity with cryptographic hashes'
    },
    {
      icon: Globe,
      title: 'Decentralized',
      description: 'No single point of failure - your documents are truly yours'
    }
  ]

  const quickActions = [
    {
      to: '/upload',
      icon: Upload,
      title: 'Upload Document',
      description: 'Securely store your documents on the blockchain',
      color: 'bg-blue-500'
    },
    {
      to: '/documents',
      icon: FileText,
      title: 'My Documents',
      description: 'View and manage your stored documents',
      color: 'bg-green-500'
    },
    {
      to: '/verify',
      icon: CheckCircle,
      title: 'Verify Document',
      description: 'Check if a document exists and is authentic',
      color: 'bg-purple-500'
    }
  ]

  return (
    <div className="space-y-12">
      {/* Hero Section */}
      <div className="text-center space-y-6">
        <div className="flex justify-center">
          <Shield className="h-20 w-20 text-primary-600" />
        </div>
        <h1 className="text-4xl md:text-6xl font-bold text-gray-900">
          Document Vault
        </h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto">
          Secure, decentralized document storage and verification powered by blockchain technology. 
          Your documents, your control, forever.
        </p>
        <div className="flex justify-center space-x-4">
          <Link to="/upload" className="btn-primary text-lg px-8 py-3">
            Get Started
          </Link>
          <Link to="/verify" className="btn-secondary text-lg px-8 py-3">
            Verify Document
          </Link>
        </div>
      </div>

      {/* Features Section */}
      <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
        {features.map(({ icon: Icon, title, description }, index) => (
          <div key={index} className="card text-center space-y-4">
            <div className="flex justify-center">
              <Icon className="h-12 w-12 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900">{title}</h3>
            <p className="text-gray-600">{description}</p>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="space-y-6">
        <h2 className="text-3xl font-bold text-center text-gray-900">Quick Actions</h2>
        <div className="grid md:grid-cols-3 gap-6">
          {quickActions.map(({ to, icon: Icon, title, description, color }, index) => (
            <Link
              key={index}
              to={to}
              className="card hover:shadow-lg transition-shadow duration-200 group"
            >
              <div className="space-y-4">
                <div className={`w-12 h-12 ${color} rounded-lg flex items-center justify-center group-hover:scale-110 transition-transform duration-200`}>
                  <Icon className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900">{title}</h3>
                <p className="text-gray-600">{description}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* How it Works */}
      <div className="card space-y-6">
        <h2 className="text-3xl font-bold text-center text-gray-900">How It Works</h2>
        <div className="grid md:grid-cols-3 gap-8">
          <div className="text-center space-y-3">
            <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto">
              <span className="text-primary-600 font-bold text-lg">1</span>
            </div>
            <h3 className="font-semibold text-gray-900">Upload & Encrypt</h3>
            <p className="text-gray-600">Your document is encrypted and its metadata is analyzed</p>
          </div>
          <div className="text-center space-y-3">
            <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto">
              <span className="text-primary-600 font-bold text-lg">2</span>
            </div>
            <h3 className="font-semibold text-gray-900">Blockchain Storage</h3>
            <p className="text-gray-600">Document hash and encrypted metadata are stored on blockchain</p>
          </div>
          <div className="text-center space-y-3">
            <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto">
              <span className="text-primary-600 font-bold text-lg">3</span>
            </div>
            <h3 className="font-semibold text-gray-900">Verify Anytime</h3>
            <p className="text-gray-600">Anyone can verify document authenticity using the hash</p>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Home