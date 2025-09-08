document.addEventListener('DOMContentLoaded', () => {
    const connectButton = document.getElementById('connectButton');
    const walletAddress = document.getElementById('walletAddress');
    const uploadForm = document.getElementById('uploadForm');
    const fileInput = document.getElementById('fileInput');
    const uploadStatus = document.getElementById('uploadStatus');
    const loadDocsButton = document.getElementById('loadDocsButton');
    const docsGrid = document.getElementById('docsGrid');
    const verifyForm = document.getElementById('verifyForm');
    const verifyFileInput = document.getElementById('verifyFileInput');
    const verifyStatus = document.getElementById('verifyStatus');
    const tamperForm = document.getElementById('tamperForm');
    const tamperFileInput = document.getElementById('tamperFileInput');
    const tamperStatus = document.getElementById('tamperStatus');

    const API_URL = 'http://localhost:8000';
    let account;
    let jwtToken;

    // 1. Connect to MetaMask
    connectButton.addEventListener('click', async () => {
        if (window.ethereum) {
            try {
                const accounts = await window.ethereum.request({ method: 'eth_requestAccounts' });
                account = accounts[0];
                walletAddress.textContent = `Connected: ${account}`;
                connectButton.textContent = 'Connected';
                connectButton.disabled = true;
                await login();
            } catch (error) {
                console.error('User rejected connection:', error);
                walletAddress.textContent = 'Connection failed.';
            }
        } else {
            alert('MetaMask is not installed. Please install it to use this DApp.');
        }
    });

    // 2. Authenticate with backend
    async function login() {
        if (!account) return;
        try {
            // Get nonce
            const nonceResponse = await fetch(`${API_URL}/auth/nonce?publicAddress=${account}`);
            const { nonce } = await nonceResponse.json();

            // Sign nonce
            const signature = await window.ethereum.request({
                method: 'personal_sign',
                params: [`Signing a one-time nonce: ${nonce}`, account],
            });

            // Get JWT
            const loginResponse = await fetch(`${API_URL}/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ publicAddress: account, signature }),
            });

            if (loginResponse.ok) {
                const { token } = await loginResponse.json();
                jwtToken = token;
                console.log('Login successful, JWT received.');
            } else {
                console.error('Login failed');
            }
        } catch (error) {
            console.error('Login error:', error);
        }
    }

    // 3. Upload document
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!fileInput.files[0] || !jwtToken) {
            alert('Please select a file and make sure you are logged in.');
            return;
        }

        const file = fileInput.files[0];
        
        // We need the user's public key for encryption.
        // This can be retrieved from the signature of a message.
        // For simplicity, we'll ask MetaMask for it directly.
        const publicKey = await window.ethereum.request({
            method: 'eth_getEncryptionPublicKey',
            params: [account],
        });

        const formData = new FormData();
        formData.append('file', file);
        formData.append('public_key', publicKey);

        uploadStatus.textContent = 'Uploading and processing...';
        try {
            const response = await fetch(`${API_URL}/upload`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${jwtToken}` },
                body: formData,
            });

            const result = await response.json();
            if (response.ok) {
                uploadStatus.textContent = `Upload successful! Tx: ${result.transaction_hash}`;
            } else {
                uploadStatus.textContent = `Error: ${result.detail}`;
            }
        } catch (error) {
            console.error('Upload error:', error);
            uploadStatus.textContent = 'An error occurred during upload.';
        }
    });

    // 4. Load user's documents
    loadDocsButton.addEventListener('click', async () => {
        if (!jwtToken) {
            alert('Please connect your wallet and log in first.');
            return;
        }
        docsGrid.innerHTML = 'Loading...';
        try {
            const response = await fetch(`${API_URL}/my-docs`, {
                headers: { 'Authorization': `Bearer ${jwtToken}` },
            });
            const docs = await response.json();
            docsGrid.innerHTML = '';
            if (docs.length === 0) {
                docsGrid.innerHTML = '<p>No documents found.</p>';
            } else {
                docs.forEach(doc => {
                    const card = document.createElement('div');
                    card.className = 'doc-card';
                    card.innerHTML = `
                        <h3>Document</h3>
                        <p><strong>Hash:</strong> ${doc.file_hash}</p>
                        <p><strong>Timestamp:</strong> ${new Date(doc.timestamp * 1000).toLocaleString()}</p>
                        <p><strong>Metadata (Encrypted):</strong> ${doc.encrypted_metadata.substring(0, 30)}...</p>
                    `;
                    docsGrid.appendChild(card);
                });
            }
        } catch (error) {
            console.error('Error loading documents:', error);
            docsGrid.innerHTML = '<p>Failed to load documents.</p>';
        }
    });
    
    // 5. Verify document
    verifyForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const file = verifyFileInput.files[0];
        if (!file) {
            alert('Please select a file to verify.');
            return;
        }
        const formData = new FormData();
        formData.append('file', file);
        verifyStatus.textContent = 'Verifying...';
        try {
            const response = await fetch(`${API_URL}/verify`, {
                method: 'POST',
                body: formData,
            });
            const result = await response.json();
            if (result.verified) {
                verifyStatus.innerHTML = `
                    <p><strong>Verification Successful!</strong></p>
                    <p><strong>File Hash:</strong> ${result.file_hash}</p>
                    <p><strong>Owner:</strong> ${result.owner}</p>
                    <p><strong>Timestamp:</strong> ${new Date(result.timestamp * 1000).toLocaleString()}</p>
                `;
            } else {
                verifyStatus.textContent = `Verification Failed: ${result.message}`;
            }
        } catch (error) {
            console.error('Verification error:', error);
            verifyStatus.textContent = 'An error occurred during verification.';
        }
    });

    // 6. Tamper test
    tamperForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const file = tamperFileInput.files[0];
        if (!file || !jwtToken) {
            alert('Please select a file and make sure you are logged in.');
            return;
        }
        const formData = new FormData();
        formData.append('file', file);
        tamperStatus.textContent = 'Testing...';
        try {
            const response = await fetch(`${API_URL}/remine`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${jwtToken}` },
                body: formData,
            });
            const result = await response.json();
            tamperStatus.innerHTML = `
                <p>${result.message}</p>
                <p><strong>Original Hash:</strong> ${result.original_hash}</p>
                <p><strong>Tampered Hash:</strong> ${result.tampered_hash}</p>
            `;
        } catch (error) {
            console.error('Tamper test error:', error);
            tamperStatus.textContent = 'An error occurred during the test.';
        }
    });
});
