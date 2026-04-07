// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title VerifiedAuction — typical Etherscan-verified auction (negative control, Tier 2)
/// @notice No known vulnerabilities. Standard auction pattern.
contract VerifiedAuction {
    address public highestBidder;
    uint256 public highestBid;
    address public owner;
    bool public ended;
    mapping(address => uint256) public pendingReturns;

    event BidPlaced(address bidder, uint256 amount);
    event AuctionEnded(address winner, uint256 amount);

    constructor() {
        owner = msg.sender;
    }

    function bid() external payable {
        require(!ended, "Ended");
        require(msg.value > highestBid, "Too low");
        if (highestBidder != address(0)) {
            pendingReturns[highestBidder] += highestBid;
        }
        highestBidder = msg.sender;
        highestBid = msg.value;
        emit BidPlaced(msg.sender, msg.value);
    }

    function withdraw() external {
        uint256 amount = pendingReturns[msg.sender];
        require(amount > 0, "Nothing");
        pendingReturns[msg.sender] = 0;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "Failed");
    }

    function endAuction() external {
        require(msg.sender == owner, "Not owner");
        require(!ended, "Already ended");
        ended = true;
        emit AuctionEnded(highestBidder, highestBid);
        (bool ok, ) = owner.call{value: highestBid}("");
        require(ok, "Failed");
    }
}
