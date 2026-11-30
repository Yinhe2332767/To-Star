from StarGroup.Star import *

class Cluster(QObject): # TODO
    def __init__(self, stars=None, scene=None, atls=None):
        super().__init__()

        # Basic info storage
        self.x = 0
        self.y = 0
        self.stars = []
        self.star2Index = {}
        if stars: 
            self.stars = list(stars)
            
            self.avgXYFromStars()

        # Settings
        self.TRANS_PER_STAR = 0.1 # Transparency stack-up from each star

        # Graphic items
        self.scene = scene
        self.atls = atls
        self.tex = tempStarTexture(atls) #TODO get a big texture

        # Buffer vars

        self.show()


    # -----------------------------------------------------------------------------------------------------------------------------------------------------
    # Merging logic

    def avgXYFromStars(self): 
        """Updates self.x and self.y to be the average coord of self.stars"""
        xall = 0
        for s in self.stars: xall += s.get_x()
        yall = 0
        for s in self.stars: yall += s.get_y()
        self.x = xall/len(self.stars)
        self.y = yall/len(self.stars)

    def updateStar2Index(self): 
        """Rewrites self.star2Index with content in self.stars"""
        self.star2Index = {} 
        for i in rl(self.stars): self.star2Index.update({i:self.stars})


    # -----------------------------------------------------------------------------------------------------------------------------------------------------
    # Painter

    def draw(self, scene = None):
        """Simply redraw self"""
        if scene is None: 
            scene = self.scene
        self.clear_from_scene(scene)

        current_tex = self.tex
        cx = self.x - current_tex.width() / 2
        cy = self.y - current_tex.height() / 2

        self.sprite_item = scene.addPixmap(current_tex) #type:ignore
        self.sprite_item.star_ref = self
        self.sprite_item.setPos(cx, cy) 
        self.sprite_item.setZValue(1) 
        self.sprite_item.setOpacity(len(self.stars)*self.TRANS_PER_STAR)

    def clear_from_scene(self, scene = None):
        """Clear scene info"""
        if scene is None: 
            scene = self.scene
        if self.sprite_item: 
            scene.removeItem(self.sprite_item) #type:ignore
            self.sprite_item = None

    def show(self, scene = None):
        """Appears with animation"""
        if scene is None: 
            scene = self.scene
        self.draw(scene)
        if self.sprite_item:
            self.sprite_item.setOpacity(0)
        if self.stars: 
            for s in self.stars: s.remove()
        dimInAndOut(scene, trans2=self.sprite_item.setOpacity)# type: ignore

    def remove(self, scene = None):
        """Disappears with animation"""
        if scene is None: 
            scene = self.scene
        if not self.sprite_item:
            return
        # 安全逐帧淡出
        dimInAndOut(scene, trans1=self.sprite_item.setOpacity)
        self.clear_from_scene()

    # -----------------------------------------------------------------------------------------------------------------------------------------------------
    # Getter/Setter

    def get_x(self): return self.x
    
    def set_x(self, new_x): self.x = new_x

    def get_y(self): return self.y

    def set_y(self, new_y): self.y = new_y

    def addStar(self, moreStar): self.stars.append(moreStar)

    def addStars(self, moreStars): 
        for s in moreStars: self.addStar(s)

    def removeStar(self, indexOrStar): 
        """Attempts to remove a star from self. Returns True upon success and False upon fail"""
        if isinstance(indexOrStar, int) and indexOrStar < len(self.stars): 
            del self.star2Index[self.stars[indexOrStar]]
            del self.stars[indexOrStar]
            return True
        elif isinstance(indexOrStar, Star): 
            del self.stars[self.star2Index[indexOrStar]]
            del self.star2Index[indexOrStar]
            return False
        else: 
            return False
        
    def removeStars(self, indexOrStars): 
        """No return"""
        for s in indexOrStars: self.removeStar(s)