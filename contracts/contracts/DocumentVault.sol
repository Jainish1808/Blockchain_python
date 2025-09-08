// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract DocumentVault {
    struct Document {
        address owner;
        string encryptedMetadata;
        bytes32 fileHash;
        uint256 timestamp;
    }

    mapping(bytes32 => Document) private documents;
    bytes32[] private documentHashes;

    event DocumentAdded(
        bytes32 indexed fileHash,
        address indexed owner,
        uint256 timestamp
    );

    function addDocument(string calldata _encryptedMetadata, bytes32 _fileHash) public {
        require(documents[_fileHash].timestamp == 0, "Document with this hash already exists.");
        
        documents[_fileHash] = Document({
            owner: msg.sender,
            encryptedMetadata: _encryptedMetadata,
            fileHash: _fileHash,
            timestamp: block.timestamp
        });
        
        documentHashes.push(_fileHash);
        
        emit DocumentAdded(_fileHash, msg.sender, block.timestamp);
    }

    function getDocument(bytes32 _fileHash) public view returns (address, string memory, uint256) {
        Document storage doc = documents[_fileHash];
        require(doc.timestamp != 0, "Document not found.");
        return (doc.owner, doc.encryptedMetadata, doc.timestamp);
    }

    function getDocumentHashes() public view returns (bytes32[] memory) {
        return documentHashes;
    }

    function getDocumentsByOwner(address _owner) public view returns (bytes32[] memory, string[] memory) {
        bytes32[] memory ownerHashes = new bytes32[](documentHashes.length);
        string[] memory ownerMetadata = new string[](documentHashes.length);
        uint256 count = 0;

        for (uint i = 0; i < documentHashes.length; i++) {
            if (documents[documentHashes[i]].owner == _owner) {
                ownerHashes[count] = documentHashes[i];
                ownerMetadata[count] = documents[documentHashes[i]].encryptedMetadata;
                count++;
            }
        }

        bytes32[] memory finalHashes = new bytes32[](count);
        string[] memory finalMetadata = new string[](count);

        for (uint i = 0; i < count; i++) {
            finalHashes[i] = ownerHashes[i];
            finalMetadata[i] = ownerMetadata[i];
        }

        return (finalHashes, finalMetadata);
    }
}
