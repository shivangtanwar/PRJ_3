// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title UncheckedTransfer — unchecked low-level call (SWC-104)
/// @dev Ground truth: SWC-104 lines 18-19
contract UncheckedTransfer {
    address public owner;
    mapping(address => uint256) public balances;

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    // VULNERABILITY (SWC-104): return value of call not checked
    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount);
        balances[msg.sender] -= amount;
        msg.sender.call{value: amount}("");
    }

    receive() external payable {}
}
