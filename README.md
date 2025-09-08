# Document Vault - Blockchain Document Storage

A secure, decentralized document storage and verification system built with FastAPI, React, and Ethereum blockchain.

## Features

- 🔐 **Secure Encryption**: Documents are encrypted before blockchain storage
- 🛡️ **Blockchain Verification**: Document integrity guaranteed by blockchain immutability
- ⚡ **Fast Verification**: Instant document authenticity verification
- 🌐 **Decentralized**: No single point of failure
- 📱 **Modern UI**: Beautiful, responsive React frontend
- 🔗 **Web3 Integration**: MetaMask wallet connection

## Quick Start

### Prerequisites

- Node.js (v16 or higher)
- Python 3.8+
- MetaMask browser extension
- Ganache (for local blockchain)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd document-vault
   ```

2. **Run setup script**
   ```bash
   setup.bat
   ```

3. **Start Ganache**
   - Open Ganache
   - Create a new workspace or use quickstart
   - Make sure it's running on port 7545

4. **Start the application**
   ```bash
   start.bat
   ```

5. **Open your browser**
   - Navigate to `http://localhost:8000`
   - Connect your MetaMask wallet
   - Start uploading and verifying documents!

## Manual Setup

### Backend Setup

```bash
cd backend
pip install fastapi uvicorn python-multipart web3 python-dotenv pyjwt cryptography google-generativeai
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run build
```

## Environment Configuration

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY="your-gemini-api-key"
JWT_SECRET="your-jwt-secret"
GANACHE_URL="http://127.0.0.1:7545"
DEPLOYER_PRIVATE_KEY="your-ganache-private-key"
```

## API Endpoints

- `GET /` - Frontend application
- `GET /docs` - API documentation
- `POST /auth/login` - Wallet authentication
- `POST /upload` - Upload document
- `GET /my-docs` - Get user documents
- `POST /verify` - Verify document
- `POST /remine` - Test tamper detection

## Architecture

### Backend (FastAPI)
- **Authentication**: Web3 signature-based auth
- **Storage**: Blockchain + encrypted metadata
- **AI Integration**: Gemini API for metadata extraction
- **Security**: JWT tokens, encryption

### Frontend (React)
- **Framework**: React 18 with Vite
- **Styling**: Tailwind CSS
- **Web3**: Ethers.js for blockchain interaction
- **State**: Context API for wallet management
- **UI**: Modern, responsive design

### Blockchain
- **Network**: Ethereum (Ganache for development)
- **Contract**: DocumentVault smart contract
- **Storage**: File hashes and encrypted metadata

## Usage

1. **Connect Wallet**: Click "Connect Wallet" and approve MetaMask connection
2. **Upload Document**: 
   - Go to Upload page
   - Drag & drop or select file
   - Enter public key for encryption
   - Submit transaction
3. **View Documents**: Check "My Documents" to see uploaded files
4. **Verify Document**: Upload any file to check if it exists on blockchain

## Security Features

- **Encryption**: All metadata encrypted before blockchain storage
- **Immutability**: Blockchain ensures document integrity
- **Authentication**: Web3 signature-based authentication
- **Tamper Detection**: Any file modification changes the hash

## Development

### Project Structure
```
document-vault/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── main.py   # Main application
│   │   ├── core/     # Configuration
│   │   └── services/ # Business logic
├── frontend/          # React frontend
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── contexts/
│   │   └── services/
├── contracts/         # Smart contracts
└── setup.bat         # Setup script
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Troubleshooting

### Common Issues

1. **MetaMask not connecting**
   - Ensure MetaMask is installed and unlocked
   - Check if you're on the correct network

2. **Ganache connection failed**
   - Verify Ganache is running on port 7545
   - Check the RPC URL in .env file

3. **Frontend not loading**
   - Run `npm run build` in frontend directory
   - Restart the backend server

4. **Transaction failed**
   - Ensure you have enough ETH in your wallet
   - Check if the contract is deployed

## License

MIT License - see LICENSE file for details

## Support

For support, please open an issue on GitHub or contact the development team.