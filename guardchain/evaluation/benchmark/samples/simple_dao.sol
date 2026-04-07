// SPDX-License-Identifier: MIT
pragma solidity ^0.6.0;

/**
 * @title SimpleDAO
 * @notice Classic DAO with reentrancy + unchecked send (SWC-107, SWC-113)
 * @dev Medium-complexity contract. ~60 LoC.
 *      Ground truth: SWC-107 lines 35-37, SWC-113 line 47
 */
contract SimpleDAO {
    mapping(address => uint256) public credit;
    
    event Deposited(address indexed sender, uint256 amount);
    event Withdrawn(address indexed sender, uint256 amount);
    
    function deposit() external payable {
        credit[msg.sender] += msg.value;
        emit Deposited(msg.sender, msg.value);
    }
    
    function withdraw(uint256 amount) external {
        require(credit[msg.sender] >= amount, "Insufficient credit");
        
        // VULNERABILITY (SWC-107): External call before state update
        (bool success, ) = msg.sender.call.value(amount)("");
        require(success, "Transfer failed");
        
        credit[msg.sender] -= amount;
        emit Withdrawn(msg.sender, amount);
    }
    
    function withdrawAll() external {
        uint256 amount = credit[msg.sender];
        require(amount > 0, "Nothing to withdraw");
        
        // VULNERABILITY (SWC-113): send() return value unchecked
        msg.sender.send(amount);
        credit[msg.sender] = 0;
    }
    
    function getBalance() external view returns (uint256) {
        return address(this).balance;
    }
    
    function creditOf(address addr) external view returns (uint256) {
        return credit[addr];
    }
}
