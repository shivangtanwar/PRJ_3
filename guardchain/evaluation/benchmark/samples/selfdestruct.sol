// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title SelfdestructVulnerable
 * @notice Sample contract with unprotected selfdestruct (SWC-106).
 * @dev Ground truth: line 14 (selfdestruct callable by anyone).
 */
contract SelfdestructVulnerable {
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    // VULNERABILITY: No access control on selfdestruct
    function destroy() external {
        selfdestruct(payable(msg.sender));
    }

    function deposit() external payable {}

    function getBalance() external view returns (uint256) {
        return address(this).balance;
    }
}
