// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title VerifiedVesting — typical vesting contract (negative control, Tier 2)
/// @notice No known vulnerabilities.
contract VerifiedVesting {
    address public immutable beneficiary;
    uint256 public immutable start;
    uint256 public immutable duration;
    uint256 public released;

    constructor(address _beneficiary, uint256 _duration) payable {
        beneficiary = _beneficiary;
        start = block.timestamp;
        duration = _duration;
    }

    function vestedAmount() public view returns (uint256) {
        if (block.timestamp < start) return 0;
        uint256 elapsed = block.timestamp - start;
        if (elapsed >= duration) return address(this).balance + released;
        return (address(this).balance + released) * elapsed / duration;
    }

    function release() external {
        require(msg.sender == beneficiary, "Not beneficiary");
        uint256 releasable = vestedAmount() - released;
        require(releasable > 0, "Nothing");
        released += releasable;
        (bool ok, ) = beneficiary.call{value: releasable}("");
        require(ok, "Failed");
    }

    receive() external payable {}
}
