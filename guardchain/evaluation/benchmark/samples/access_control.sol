// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title AccessControlFlawed
 * @notice tx.origin auth + missing access control (SWC-115, SWC-105)
 * @dev Ground truth: SWC-115 line 26, SWC-105 line 33
 */
contract AccessControlFlawed {
    address public owner;
    mapping(address => bool) public admins;
    uint256 public treasuryBalance;
    
    event AdminAdded(address admin);
    event FundsTransferred(address to, uint256 amount);
    
    constructor() {
        owner = msg.sender;
    }
    
    // VULNERABILITY (SWC-115): tx.origin used for authentication
    function transferOwnership(address newOwner) external {
        require(tx.origin == owner, "Not owner");
        owner = newOwner;
    }
    
    // VULNERABILITY (SWC-105): No access control on critical function
    function drainFunds(address payable to) external {
        uint256 balance = address(this).balance;
        (bool success, ) = to.call{value: balance}("");
        require(success, "Transfer failed");
        emit FundsTransferred(to, balance);
    }
    
    function addAdmin(address admin) external {
        require(msg.sender == owner, "Not owner");
        admins[admin] = true;
        emit AdminAdded(admin);
    }
    
    function deposit() external payable {
        treasuryBalance += msg.value;
    }
    
    receive() external payable {}
}
