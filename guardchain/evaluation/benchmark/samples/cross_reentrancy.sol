// SPDX-License-Identifier: MIT
pragma solidity ^0.6.0;

/// @title CrossReentrancy — cross-function reentrancy via shared state (SWC-107)
/// @dev Ground truth: SWC-107 lines 24-28
contract CrossReentrancy {
    mapping(address => uint256) public balances;
    mapping(address => bool) public authorized;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    function authorize(address user) external {
        require(balances[msg.sender] > 0, "Deposit first");
        authorized[user] = true;
    }

    // VULNERABILITY (SWC-107): external call before balance update
    function withdrawFor(address payable user) external {
        require(authorized[user], "Not authorized");
        uint256 amt = balances[user];
        (bool ok, ) = user.call.value(amt)("");
        require(ok);
        balances[user] = 0;
    }

    receive() external payable {}
}
