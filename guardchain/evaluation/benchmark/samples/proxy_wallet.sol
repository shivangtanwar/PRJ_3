// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title ProxyWallet — proxy with unguarded delegatecall (SWC-112)
/// @dev Ground truth: SWC-112 lines 16-19
contract ProxyWallet {
    address public implementation;
    address public admin;

    constructor(address _impl) {
        admin = msg.sender;
        implementation = _impl;
    }

    // VULNERABILITY (SWC-112): no access control on delegatecall
    fallback() external payable {
        (bool ok, ) = implementation.delegatecall(msg.data);
        require(ok);
    }

    function setImpl(address _impl) external {
        require(msg.sender == admin);
        implementation = _impl;
    }

    receive() external payable {}
}
