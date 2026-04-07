// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title SafeOwnable — correct access control pattern (negative control, Tier 1)
/// @notice Uses msg.sender, not tx.origin. Proper checks-effects-interactions.
contract SafeOwnable {
    address private _owner;
    event OwnershipTransferred(address indexed old, address indexed current);

    constructor() {
        _owner = msg.sender;
        emit OwnershipTransferred(address(0), msg.sender);
    }

    modifier onlyOwner() {
        require(msg.sender == _owner, "Not owner");
        _;
    }

    function owner() external view returns (address) {
        return _owner;
    }

    function transferOwnership(address newOwner) external onlyOwner {
        require(newOwner != address(0), "Zero address");
        emit OwnershipTransferred(_owner, newOwner);
        _owner = newOwner;
    }

    function renounceOwnership() external onlyOwner {
        emit OwnershipTransferred(_owner, address(0));
        _owner = address(0);
    }
}
