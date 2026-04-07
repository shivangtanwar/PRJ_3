// SPDX-License-Identifier: MIT
// SWC-107: Reentrancy via ERC-20 token callback
pragma solidity ^0.8.0;

/**
 * @title ERC20Reentrancy
 * @notice ERC-20 token with a transfer hook that enables reentrancy.
 *         The _beforeTransfer callback calls the recipient, allowing
 *         re-entrant calls before the balance state is updated.
 */
contract ERC20Reentrancy {
    string public name = "ReentrantToken";
    string public symbol = "REENT";
    uint8 public decimals = 18;
    uint256 public totalSupply;

    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;

    event Transfer(address indexed from, address indexed to, uint256 value);

    constructor(uint256 _initialSupply) {
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
    }

    // VULNERABLE: External call to recipient BEFORE balance update (SWC-107)
    function transfer(address to, uint256 amount) external returns (bool) {
        require(balanceOf[msg.sender] >= amount, "Insufficient balance");

        // Notify recipient before state update — reentrancy vector
        _notifyReceiver(to, amount);  // Line 33: external call before state change

        balanceOf[msg.sender] -= amount;  // state update AFTER call
        balanceOf[to] += amount;
        emit Transfer(msg.sender, to, amount);
        return true;
    }

    function _notifyReceiver(address to, uint256 amount) internal {
        // Call to recipient — if recipient is a contract, it can re-enter
        (bool success, ) = to.call(
            abi.encodeWithSignature("onTokenReceived(address,uint256)", msg.sender, amount)
        );
        // Intentionally ignoring return value
    }

    function approve(address spender, uint256 amount) external returns (bool) {
        allowance[msg.sender][spender] = amount;
        return true;
    }

    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        require(balanceOf[from] >= amount, "Insufficient balance");
        require(allowance[from][msg.sender] >= amount, "Insufficient allowance");

        _notifyReceiver(to, amount);  // Same reentrancy vector

        allowance[from][msg.sender] -= amount;
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        emit Transfer(from, to, amount);
        return true;
    }
}
