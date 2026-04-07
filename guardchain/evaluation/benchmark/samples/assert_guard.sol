// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title AssertGuard — assert misuse in token math (SWC-110)
/// @dev Ground truth: SWC-110 lines 18-19
contract AssertGuard {
    mapping(address => uint256) public balances;
    uint256 public totalSupply;

    function mint(uint256 amount) external {
        balances[msg.sender] += amount;
        totalSupply += amount;
    }

    function burn(uint256 amount) external {
        require(balances[msg.sender] >= amount);
        balances[msg.sender] -= amount;
        // VULNERABILITY (SWC-110): assert for user-controllable invariant
        assert(balances[msg.sender] + amount == balances[msg.sender] + amount);
        totalSupply -= amount;
    }

    function transfer(address to, uint256 amount) external {
        require(balances[msg.sender] >= amount);
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
}
