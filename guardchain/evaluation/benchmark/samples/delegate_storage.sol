// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title DelegateStorage — delegatecall with storage collision (SWC-112)
/// @dev Ground truth: SWC-112 lines 20-22
contract DelegateStorage {
    address public owner;
    uint256 public storedValue;

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {}

    // VULNERABILITY (SWC-112): delegatecall to arbitrary address
    function execute(address target, bytes calldata data) external returns (bytes memory) {
        (bool ok, bytes memory result) = target.delegatecall(data);
        require(ok, "Call failed");
        return result;
    }

    receive() external payable {}
}
