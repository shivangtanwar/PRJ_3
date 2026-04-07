// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title VerifiedMultisig — proper multisig (negative control, Tier 2)
/// @notice Correct confirmation checks before execution.
contract VerifiedMultisig {
    address[] public owners;
    mapping(address => bool) public isOwner;
    uint256 public threshold;

    struct Txn {
        address to;
        uint256 value;
        bool executed;
        uint256 confirmations;
    }

    Txn[] public txns;
    mapping(uint256 => mapping(address => bool)) public confirmed;

    constructor(address[] memory _owners, uint256 _threshold) {
        require(_owners.length >= _threshold && _threshold > 0);
        for (uint256 i = 0; i < _owners.length; i++) {
            isOwner[_owners[i]] = true;
            owners.push(_owners[i]);
        }
        threshold = _threshold;
    }

    function submit(address to, uint256 value) external {
        require(isOwner[msg.sender], "Not owner");
        txns.push(Txn(to, value, false, 0));
    }

    function confirm(uint256 id) external {
        require(isOwner[msg.sender] && !confirmed[id][msg.sender]);
        confirmed[id][msg.sender] = true;
        txns[id].confirmations++;
    }

    function execute(uint256 id) external {
        require(isOwner[msg.sender]);
        Txn storage t = txns[id];
        require(!t.executed && t.confirmations >= threshold, "Not ready");
        t.executed = true;
        (bool ok, ) = t.to.call{value: t.value}("");
        require(ok);
    }

    receive() external payable {}
}
