// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title MultiSigWallet
 * @notice Larger contract for worst-case profiling (~120 LoC)
 * @dev Ground truth: SWC-105 line 94 (no check on execute), SWC-107 line 98
 */
contract MultiSigWallet {
    struct Transaction {
        address to;
        uint256 value;
        bytes data;
        bool executed;
        uint256 numConfirmations;
    }
    
    address[] public owners;
    mapping(address => bool) public isOwner;
    uint256 public numConfirmationsRequired;
    
    Transaction[] public transactions;
    mapping(uint256 => mapping(address => bool)) public isConfirmed;
    
    event SubmitTransaction(
        address indexed owner, uint256 indexed txIndex, address indexed to, uint256 value
    );
    event ConfirmTransaction(address indexed owner, uint256 indexed txIndex);
    event RevokeConfirmation(address indexed owner, uint256 indexed txIndex);
    event ExecuteTransaction(address indexed owner, uint256 indexed txIndex);
    event Deposit(address indexed sender, uint256 amount);
    
    modifier onlyOwner() {
        require(isOwner[msg.sender], "Not owner");
        _;
    }
    
    modifier txExists(uint256 _txIndex) {
        require(_txIndex < transactions.length, "Tx does not exist");
        _;
    }
    
    modifier notExecuted(uint256 _txIndex) {
        require(!transactions[_txIndex].executed, "Already executed");
        _;
    }
    
    constructor(address[] memory _owners, uint256 _numConfirmationsRequired) {
        require(_owners.length > 0, "Owners required");
        require(
            _numConfirmationsRequired > 0 &&
            _numConfirmationsRequired <= _owners.length,
            "Invalid confirmations"
        );
        
        for (uint256 i = 0; i < _owners.length; i++) {
            address owner = _owners[i];
            require(owner != address(0), "Invalid owner");
            require(!isOwner[owner], "Duplicate owner");
            isOwner[owner] = true;
            owners.push(owner);
        }
        numConfirmationsRequired = _numConfirmationsRequired;
    }
    
    receive() external payable {
        emit Deposit(msg.sender, msg.value);
    }
    
    function submitTransaction(address _to, uint256 _value, bytes calldata _data)
        external onlyOwner
    {
        transactions.push(Transaction({
            to: _to,
            value: _value,
            data: _data,
            executed: false,
            numConfirmations: 0
        }));
        emit SubmitTransaction(msg.sender, transactions.length - 1, _to, _value);
    }
    
    function confirmTransaction(uint256 _txIndex)
        external onlyOwner txExists(_txIndex) notExecuted(_txIndex)
    {
        require(!isConfirmed[_txIndex][msg.sender], "Already confirmed");
        isConfirmed[_txIndex][msg.sender] = true;
        transactions[_txIndex].numConfirmations += 1;
        emit ConfirmTransaction(msg.sender, _txIndex);
    }
    
    // VULNERABILITY (SWC-105): Missing confirmation count check before execute
    function executeTransaction(uint256 _txIndex)
        external txExists(_txIndex) notExecuted(_txIndex)
    {
        Transaction storage txn = transactions[_txIndex];
        // NOTE: Missing check for numConfirmations >= numConfirmationsRequired
        txn.executed = true;
        
        // VULNERABILITY (SWC-107): External call with state already updated
        (bool success, ) = txn.to.call{value: txn.value}(txn.data);
        require(success, "Tx failed");
        emit ExecuteTransaction(msg.sender, _txIndex);
    }
    
    function revokeConfirmation(uint256 _txIndex)
        external onlyOwner txExists(_txIndex) notExecuted(_txIndex)
    {
        require(isConfirmed[_txIndex][msg.sender], "Not confirmed");
        isConfirmed[_txIndex][msg.sender] = false;
        transactions[_txIndex].numConfirmations -= 1;
        emit RevokeConfirmation(msg.sender, _txIndex);
    }
    
    function getOwners() external view returns (address[] memory) {
        return owners;
    }
    
    function getTransactionCount() external view returns (uint256) {
        return transactions.length;
    }
    
    function getTransaction(uint256 _txIndex)
        external view
        returns (address to, uint256 value, bytes memory data, bool executed, uint256 numConfirmations)
    {
        Transaction storage txn = transactions[_txIndex];
        return (txn.to, txn.value, txn.data, txn.executed, txn.numConfirmations);
    }
}
