// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title KillableToken — selfdestruct in token contract (SWC-106)
/// @dev Ground truth: SWC-106 lines 25-27
contract KillableToken {
    address public owner;
    mapping(address => uint256) public balances;
    uint256 public totalSupply;

    constructor() {
        owner = msg.sender;
    }

    function mint(address to, uint256 amount) external {
        require(msg.sender == owner);
        balances[to] += amount;
        totalSupply += amount;
    }

    function transfer(address to, uint256 amount) external {
        require(balances[msg.sender] >= amount);
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }

    // VULNERABILITY (SWC-106): no access control on selfdestruct
    function destroy() external {
        selfdestruct(payable(msg.sender));
    }
}
