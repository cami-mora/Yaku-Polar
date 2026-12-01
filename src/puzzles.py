from dataclasses import dataclass, field

MESSAGES = ('Sabía que vendrías por ella. Hay cosas de ti que nunca han cambiado', 'Los relojes dejaron de coincidir. Sigue el recorrido, no las horas')
@dataclass
class FloorOne:
    symbols: bool = False
    elixir: bool = False
    revealed: set = field(default_factory=set)
    photos: bool = False
    clues: list = field(default_factory=list)
    def solve_symbols(self, order):
        self.symbols |= tuple(order) in ((0,1,2,3),(2,1,0,3))
        return self.symbols
    def reveal(self, index):
        if not self.elixir or index not in (0,1): return False
        if index not in self.revealed:
            self.revealed.add(index); self.clues.append(MESSAGES[index])
        return True
    def solve_photos(self, order):
        if self.symbols and self.elixir and tuple(order)==(0,1,2,3):
            self.photos=True
        return self.photos
