// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/// @title TimestampLottery — block.timestamp for randomness (SWC-116)
/// @dev Ground truth: SWC-116 lines 22-26
contract TimestampLottery {
    address public owner;
    uint256 public ticketPrice;
    address[] public players;

    constructor(uint256 _price) {
        owner = msg.sender;
        ticketPrice = _price;
    }

    function buyTicket() external payable {
        require(msg.value >= ticketPrice, "Underpaid");
        players.push(msg.sender);
    }

    // VULNERABILITY (SWC-116): block.timestamp used for winner selection
    function pickWinner() external {
        require(msg.sender == owner);
        require(players.length > 0);
        uint256 idx = uint256(keccak256(abi.encodePacked(block.timestamp))) % players.length;
        (bool ok, ) = players[idx].call{value: address(this).balance}("");
        require(ok);
        delete players;
    }

    receive() external payable {}
}
