// SPDX-License-Identifier: MIT
pragma solidity ^0.7.0;

/**
 * @title OverflowVulnerable
 * @notice Sample contract with integer overflow (SWC-101).
 * @dev Uses Solidity <0.8 (no built-in overflow checks).
 *      Ground truth: line 16 (unchecked addition).
 */
contract OverflowVulnerable {
    mapping(address => uint256) public balances;

    function deposit() external payable {
        // VULNERABILITY: Integer overflow possible in Solidity <0.8
        balances[msg.sender] += msg.value;
    }

    function transfer(address to, uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        // VULNERABILITY: Potential underflow/overflow
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }

    function getBalance(address account) external view returns (uint256) {
        return balances[account];
    }
}
