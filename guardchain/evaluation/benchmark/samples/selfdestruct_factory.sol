// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title SelfdestructFactory — selfdestruct in factory pattern (SWC-106)
/// @dev Ground truth: SWC-106 lines 17-18
contract SelfdestructFactory {
    address public creator;
    mapping(address => bool) public spawned;

    constructor() {
        creator = msg.sender;
    }

    function spawn() external returns (address) {
        spawned[msg.sender] = true;
        return address(this);
    }

    // VULNERABILITY (SWC-106): anyone can destroy the factory
    function kill() external {
        selfdestruct(payable(msg.sender));
    }

    receive() external payable {}
}
