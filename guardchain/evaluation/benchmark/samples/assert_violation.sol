// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title AssertViolation — incorrect use of assert (SWC-110)
/// @dev Ground truth: SWC-110 lines 21-22, SWC-110 lines 28-29
contract AssertViolation {
    mapping(address => uint256) public balances;
    uint256 public totalDeposits;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
        totalDeposits += msg.value;
    }

    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient");
        balances[msg.sender] -= amount;
        totalDeposits -= amount;

        // VULNERABILITY (SWC-110): assert used for input validation
        assert(totalDeposits >= 0);

        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok);
    }

    // VULNERABILITY (SWC-110): assert for invariant that can be broken
    function invariantCheck() external view {
        assert(address(this).balance == totalDeposits);
    }
}
