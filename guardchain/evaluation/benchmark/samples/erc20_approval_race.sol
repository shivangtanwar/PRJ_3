// SPDX-License-Identifier: MIT
// SWC-114: Transaction Order Dependence (Approve Race Condition)
pragma solidity ^0.8.0;

/**
 * @title ERC20ApprovalRace
 * @notice ERC-20 token vulnerable to the approve() race condition.
 *         The standard approve() pattern allows a spender to front-run
 *         an allowance change and spend both the old and new allowance.
 *         Fix: use increaseAllowance/decreaseAllowance instead.
 */
contract ERC20ApprovalRace {
    string public name = "RaceToken";
    string public symbol = "RACE";
    uint8 public decimals = 18;
    uint256 public totalSupply;

    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    constructor(uint256 _initialSupply) {
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
    }

    function transfer(address to, uint256 amount) external returns (bool) {
        require(balanceOf[msg.sender] >= amount, "Insufficient balance");
        balanceOf[msg.sender] -= amount;
        balanceOf[to] += amount;
        emit Transfer(msg.sender, to, amount);
        return true;
    }

    // VULNERABLE: Standard approve() is susceptible to race condition (SWC-114)
    // An attacker (spender) watching the mempool can front-run the owner's
    // approve(spender, newAmount) by calling transferFrom with the old allowance,
    // then spending the new allowance too, effectively spending old + new.
    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;  // Line 43: race condition
        emit Approval(msg.sender, spender, amount);
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        require(balanceOf[from] >= amount, "Insufficient balance");
        require(allowance[from][msg.sender] >= amount, "Insufficient allowance");
        allowance[from][msg.sender] -= amount;
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        emit Transfer(from, to, amount);
        return true;
    }
}
