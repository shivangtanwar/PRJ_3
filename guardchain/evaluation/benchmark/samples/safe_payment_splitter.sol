// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title SafePaymentSplitter — proper payment split (negative control, Tier 1)
contract SafePaymentSplitter {
    address[] public payees;
    mapping(address => uint256) public shares;
    uint256 public totalShares;
    mapping(address => uint256) public released;

    constructor(address[] memory _payees, uint256[] memory _shares) {
        require(_payees.length == _shares.length, "Mismatch");
        for (uint256 i = 0; i < _payees.length; i++) {
            require(_payees[i] != address(0) && _shares[i] > 0);
            payees.push(_payees[i]);
            shares[_payees[i]] = _shares[i];
            totalShares += _shares[i];
        }
    }

    function claim() external {
        uint256 owed = (address(this).balance + released[msg.sender]) * shares[msg.sender] / totalShares - released[msg.sender];
        require(owed > 0, "Nothing owed");
        released[msg.sender] += owed;
        (bool ok, ) = msg.sender.call{value: owed}("");
        require(ok, "Transfer failed");
    }

    receive() external payable {}
}
