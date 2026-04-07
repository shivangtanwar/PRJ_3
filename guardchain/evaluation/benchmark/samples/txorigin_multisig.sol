// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title TxOriginMultisig — tx.origin in multisig confirm (SWC-115)
/// @dev Ground truth: SWC-115 lines 20-21
contract TxOriginMultisig {
    address public admin;
    mapping(address => bool) public signers;
    uint256 public threshold;

    constructor(uint256 _threshold) {
        admin = msg.sender;
        threshold = _threshold;
    }

    function addSigner(address s) external {
        // VULNERABILITY (SWC-115): tx.origin used for access control
        require(tx.origin == admin, "Unauthorized");
        signers[s] = true;
    }

    function removeSigner(address s) external {
        require(msg.sender == admin, "Unauthorized");
        signers[s] = false;
    }
}
