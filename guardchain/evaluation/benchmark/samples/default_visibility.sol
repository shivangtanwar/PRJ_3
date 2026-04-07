// SPDX-License-Identifier: MIT
pragma solidity ^0.6.0;

/// @title DefaultVisibility — functions with default visibility (SWC-100)
/// @dev Ground truth: SWC-100 lines 14-16, SWC-100 lines 19-21
contract DefaultVisibility {
    address owner;
    uint256 funds;

    constructor() public {
        owner = msg.sender;
    }

    // VULNERABILITY (SWC-100): function with default (public) visibility
    function setOwner(address _owner) {
        owner = _owner;
    }

    // VULNERABILITY (SWC-100): critical function with default visibility
    function withdrawFunds() {
        require(funds > 0);
        msg.sender.send(funds);
        funds = 0;
    }

    function deposit() external payable {
        funds += msg.value;
    }
}
