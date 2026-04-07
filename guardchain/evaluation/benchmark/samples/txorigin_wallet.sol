// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title TxOriginWallet — tx.origin phishing (SWC-115)
/// @dev Ground truth: SWC-115 lines 17-18
contract TxOriginWallet {
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {}

    // VULNERABILITY (SWC-115): tx.origin for authorization
    function transferTo(address payable to, uint256 amount) external {
        require(tx.origin == owner, "Not owner");
        (bool ok, ) = to.call{value: amount}("");
        require(ok);
    }

    receive() external payable {}
}
